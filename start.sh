#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNTIME_DIR="$ROOT_DIR/.runtime"
BACKEND_LOG="$RUNTIME_DIR/backend.log"
FRONTEND_LOG="$RUNTIME_DIR/frontend.log"
BACKEND_PID_FILE="$RUNTIME_DIR/backend.pid"
FRONTEND_PID_FILE="$RUNTIME_DIR/frontend.pid"
FRONTEND_DIR="$ROOT_DIR/frontend/kid-basketball"
FRONTEND_MP_WEIXIN_DIST_DIR="$FRONTEND_DIR/dist/dev/mp-weixin"

BACKEND_HOST="127.0.0.1"
BACKEND_PORT="8000"
FRONTEND_HOST="127.0.0.1"
FRONTEND_PORT="5173"
DEFAULT_FRONTEND_PLATFORM="h5"
FRONTEND_PLATFORM="$DEFAULT_FRONTEND_PLATFORM"
FRONTEND_NPM_SCRIPT="dev:h5"
CURRENT_STEP="初始化"

print_usage() {
  printf '用法: %s [h5|mp-weixin]\n' "$(basename "$0")"
  printf '默认参数: %s\n' "$DEFAULT_FRONTEND_PLATFORM"
}

info() {
  printf '[INFO] %s\n' "$1"
}

warn() {
  printf '[WARN] %s\n' "$1"
}

error() {
  printf '[ERROR] %s\n' "$1" >&2
  exit 1
}

set_current_step() {
  CURRENT_STEP="$1"
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || error "缺少命令：$1"
}

require_file() {
  [[ -f "$1" ]] || error "缺少文件：$1"
}

ensure_python_version_supported() {
  local version_output
  local major
  local minor
  version_output="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  major="${version_output%%.*}"
  minor="${version_output##*.}"

  if (( major < 3 || (major == 3 && minor < 8) )); then
    error "当前 python3 版本为 ${version_output}，低于后端最低要求 3.8。请升级 Python 后重试。"
  fi

  if (( major == 3 && minor < 10 )); then
    warn "当前 python3 版本为 ${version_output}。脚本将继续启动，但若后端再次引入 Python 3.10+ 语法，可能出现兼容性问题。"
  fi
}

is_pid_running() {
  local pid="$1"
  kill -0 "$pid" >/dev/null 2>&1
}

print_log_excerpt() {
  local label="$1"
  local log_file="$2"

  if [[ ! -f "$log_file" ]]; then
    return 0
  fi

  printf '[INFO] %s日志: %s\n' "$label" "$log_file" >&2
  printf '[INFO] 查看更多: tail -n 50 "%s"\n' "$log_file" >&2

  if [[ -s "$log_file" ]]; then
    printf '[INFO] %s日志尾部（最近 20 行）:\n' "$label" >&2
    tail -n 20 "$log_file" >&2 || true
  fi
}

show_failure_summary() {
  local exit_code="$1"

  printf '\n' >&2
  printf '[ERROR] start.sh 执行失败（步骤：%s，退出码：%s）\n' "$CURRENT_STEP" "$exit_code" >&2

  if [[ -f "$BACKEND_PID_FILE" ]]; then
    printf '[INFO] 后端 PID: %s\n' "$(cat "$BACKEND_PID_FILE")" >&2
  fi

  if [[ -f "$FRONTEND_PID_FILE" ]]; then
    printf '[INFO] 前端 PID: %s\n' "$(cat "$FRONTEND_PID_FILE")" >&2
  fi

  if [[ -f "$ROOT_DIR/docker-compose.yml" ]] && command -v docker >/dev/null 2>&1; then
    if docker info >/dev/null 2>&1; then
      printf '[INFO] 基础设施状态（docker compose ps）:\n' >&2
      (
        cd "$ROOT_DIR"
        docker compose ps
      ) >&2 || true
    fi
  fi

  print_log_excerpt "后端" "$BACKEND_LOG"
  print_log_excerpt "前端" "$FRONTEND_LOG"
}

on_exit() {
  local exit_code="$?"
  if [[ "$exit_code" -ne 0 ]]; then
    show_failure_summary "$exit_code"
  fi
}

trap on_exit EXIT

stop_pid_if_running() {
  local pid="$1"
  local label="$2"
  local child_pid

  if [[ -z "$pid" ]] || ! is_pid_running "$pid"; then
    return 0
  fi

  while IFS= read -r child_pid; do
    [[ -n "$child_pid" ]] || continue
    stop_pid_if_running "$child_pid" "${label}子进程"
  done < <(pgrep -P "$pid" || true)

  warn "检测到${label} PID=${pid}，正在停止..."
  kill "$pid" >/dev/null 2>&1 || true

  local i
  for ((i=1; i<=10; i++)); do
    if ! is_pid_running "$pid"; then
      return 0
    fi
    sleep 1
  done

  warn "${label} 未在预期时间内退出，执行强制停止 PID=${pid}"
  kill -9 "$pid" >/dev/null 2>&1 || true
  sleep 1

  if is_pid_running "$pid"; then
    error "无法停止${label} PID=${pid}"
  fi
}

cleanup_matching_processes() {
  local label="$1"
  shift

  local pattern
  local pid
  local found="false"
  local processed_pids=""

  for pattern in "$@"; do
    while IFS= read -r pid; do
      [[ -n "$pid" ]] || continue
      case " $processed_pids " in
        *" $pid "*) continue ;;
      esac
      processed_pids="$processed_pids $pid"
      found="true"
      stop_pid_if_running "$pid" "$label"
    done < <(pgrep -f "$pattern" || true)
  done

  if [[ "$found" == "true" ]]; then
    info "${label}已清理完成"
  fi
}

cleanup_stale_pid() {
  local pid_file="$1"
  local label="${2:-旧进程}"
  if [[ -f "$pid_file" ]]; then
    local pid
    pid="$(cat "$pid_file")"
    if [[ -n "$pid" ]] && is_pid_running "$pid"; then
      stop_pid_if_running "$pid" "$label"
    fi
    /bin/rm -f "$pid_file"
  fi
}

cleanup_frontend_instances() {
  cleanup_matching_processes \
    "前端旧实例" \
    "$FRONTEND_DIR/node_modules/.bin/uni" \
    "$FRONTEND_DIR/node_modules/.bin/vite" \
    "npm run dev:h5" \
    "npm run dev:mp-weixin" \
    "uni -p mp-weixin"
}

ensure_port_free() {
  local port="$1"
  local label="$2"
  local pid
  pid="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null | head -n 1 || true)"
  if [[ -n "$pid" ]] && is_pid_running "$pid"; then
    warn "检测到${label} ${port} 被 PID=${pid} 占用，正在自动清理..."
    stop_pid_if_running "$pid" "${label}占用进程"
  fi
}

wait_for_http() {
  local url="$1"
  local retries="${2:-30}"
  local delay="${3:-1}"
  local i
  for ((i=1; i<=retries; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep "$delay"
  done
  return 1
}

wait_for_path() {
  local target_path="$1"
  local retries="${2:-30}"
  local delay="${3:-1}"
  local i
  for ((i=1; i<=retries; i++)); do
    if [[ -e "$target_path" ]]; then
      return 0
    fi
    sleep "$delay"
  done
  return 1
}

get_container_status() {
  local container_name="$1"
  local status

  status="$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$container_name" 2>/dev/null || true)"
  if [[ -z "$status" ]]; then
    printf 'missing'
    return 0
  fi

  printf '%s' "$status"
}

wait_for_infra_health() {
  local retries="${1:-40}"
  local delay="${2:-2}"
  local attempt
  local all_healthy
  local pending_statuses
  local container_name
  local container_status
  local containers=(
    "kid-basketball-postgres"
    "kid-basketball-redis"
    "kid-basketball-minio"
  )

  for ((attempt=1; attempt<=retries; attempt++)); do
    all_healthy="true"
    pending_statuses=""

    for container_name in "${containers[@]}"; do
      container_status="$(get_container_status "$container_name")"
      case "$container_status" in
        healthy)
          ;;
        unhealthy|exited|dead)
          error "基础设施容器 ${container_name} 状态异常：${container_status}。请查看 docker compose ps。"
          ;;
        *)
          all_healthy="false"
          pending_statuses="${pending_statuses}${container_name}:${container_status} "
          ;;
      esac
    done

    if [[ "$all_healthy" == "true" ]]; then
      info "基础设施健康检查通过"
      return 0
    fi

    if (( attempt == 1 || attempt % 5 == 0 )); then
      info "等待基础设施健康检查通过：${pending_statuses% }"
    fi

    sleep "$delay"
  done

  error "基础设施健康检查超时，请查看 docker compose ps 和相关容器日志。"
}

parse_frontend_platform() {
  if [[ $# -gt 1 ]]; then
    print_usage
    error "仅支持一个前端平台参数。"
  fi

  local platform="${1:-$DEFAULT_FRONTEND_PLATFORM}"
  case "$platform" in
    h5)
      FRONTEND_PLATFORM="h5"
      FRONTEND_NPM_SCRIPT="dev:h5"
      ;;
    mp-weixin)
      FRONTEND_PLATFORM="mp-weixin"
      FRONTEND_NPM_SCRIPT="dev:mp-weixin"
      ;;
    -h|--help)
      print_usage
      exit 0
      ;;
    *)
      print_usage
      error "非法参数：${platform}。仅支持 h5 或 mp-weixin。"
      ;;
  esac
}

start_backend() {
  set_current_step "启动后端服务"
  info "启动后端服务..."
  cleanup_stale_pid "$BACKEND_PID_FILE" "后端服务"
  ensure_port_free "$BACKEND_PORT" "后端端口"
  : > "$BACKEND_LOG"
  (
    cd "$ROOT_DIR"
    nohup python3 -m uvicorn backend.main:app --host "$BACKEND_HOST" --port "$BACKEND_PORT" >>"$BACKEND_LOG" 2>&1 &
    echo $! > "$BACKEND_PID_FILE"
  )

  if [[ ! -f "$BACKEND_PID_FILE" ]]; then
    error "后端 PID 文件创建失败。"
  fi

  if ! wait_for_http "http://$BACKEND_HOST:$BACKEND_PORT/health" 30 1; then
    error "后端健康检查失败，请查看日志：$BACKEND_LOG"
  fi
}

start_frontend() {
  set_current_step "启动前端服务（${FRONTEND_PLATFORM}）"
  info "启动前端服务（${FRONTEND_PLATFORM}）..."
  cleanup_frontend_instances
  cleanup_stale_pid "$FRONTEND_PID_FILE" "前端服务"
  ensure_port_free "$FRONTEND_PORT" "前端端口"
  : > "$FRONTEND_LOG"
  (
    cd "$FRONTEND_DIR"
    if [[ "$FRONTEND_PLATFORM" == "h5" ]]; then
      nohup env HOST="$FRONTEND_HOST" PORT="$FRONTEND_PORT" npm run "$FRONTEND_NPM_SCRIPT" -- --host "$FRONTEND_HOST" --port "$FRONTEND_PORT" --strictPort >>"$FRONTEND_LOG" 2>&1 &
    else
      nohup env HOST="$FRONTEND_HOST" PORT="$FRONTEND_PORT" npm run "$FRONTEND_NPM_SCRIPT" >>"$FRONTEND_LOG" 2>&1 &
    fi
    echo $! > "$FRONTEND_PID_FILE"
  )

  if [[ ! -f "$FRONTEND_PID_FILE" ]]; then
    error "前端 PID 文件创建失败。"
  fi

  local frontend_pid
  frontend_pid="$(cat "$FRONTEND_PID_FILE")"
  sleep 2
  if ! is_pid_running "$frontend_pid"; then
    error "前端进程启动失败，请查看日志：$FRONTEND_LOG"
  fi

  if [[ "$FRONTEND_PLATFORM" == "h5" ]]; then
    if ! wait_for_http "http://$FRONTEND_HOST:$FRONTEND_PORT" 30 1; then
      error "H5 前端启动失败，请查看日志：$FRONTEND_LOG"
    fi
    info "H5 前端已就绪：http://$FRONTEND_HOST:$FRONTEND_PORT"
    return
  fi

  if ! wait_for_path "$FRONTEND_MP_WEIXIN_DIST_DIR/app.json" 60 1; then
    error "微信小程序编译产物未就绪，请查看日志：$FRONTEND_LOG"
  fi

  info "微信小程序编译监听已就绪：$FRONTEND_MP_WEIXIN_DIST_DIR"
}

start_infra() {
  set_current_step "启动基础设施服务"
  info "启动基础设施服务..."
  (
    cd "$ROOT_DIR"
    docker compose up -d
  )
  wait_for_infra_health
}

main() {
  set_current_step "执行前置检查"
  parse_frontend_platform "$@"

  info "开始启动 Engineering Hub 全栈开发环境"
  info "前端目标平台：$FRONTEND_PLATFORM"
  require_command docker
  require_command python3
  require_command npm
  require_command curl
  require_command lsof
  require_command pgrep

  if ! docker compose version >/dev/null 2>&1; then
    error "当前环境不可用 docker compose"
  fi

  if ! docker info >/dev/null 2>&1; then
    error "Docker daemon 未启动，请先启动 Docker Desktop 或 Docker 服务。"
  fi

  require_file "$ROOT_DIR/.env"
  require_file "$ROOT_DIR/docker-compose.yml"
  require_file "$ROOT_DIR/backend/main.py"
  require_file "$FRONTEND_DIR/package.json"
  ensure_python_version_supported

  mkdir -p "$RUNTIME_DIR"

  start_infra
  start_backend
  start_frontend

  info "启动完成"
  printf '\n'
  printf '后端地址: http://%s:%s\n' "$BACKEND_HOST" "$BACKEND_PORT"
  printf '前端平台: %s\n' "$FRONTEND_PLATFORM"
  if [[ "$FRONTEND_PLATFORM" == "h5" ]]; then
    printf '前端地址: http://%s:%s\n' "$FRONTEND_HOST" "$FRONTEND_PORT"
  else
    printf '前端产物: %s\n' "$FRONTEND_MP_WEIXIN_DIST_DIR"
    printf '前端说明: 请使用微信开发者工具打开上述小程序产物目录\n'
  fi
  printf '后端日志: %s\n' "$BACKEND_LOG"
  printf '前端日志: %s\n' "$FRONTEND_LOG"
  printf '后端 PID: %s\n' "$(cat "$BACKEND_PID_FILE")"
  printf '前端 PID: %s\n' "$(cat "$FRONTEND_PID_FILE")"
}

main "$@"
