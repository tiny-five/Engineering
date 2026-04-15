import fs from 'node:fs'
import path from 'node:path'
import process from 'node:process'

const projectRoot = path.resolve(process.cwd())
const manifestPath = path.join(projectRoot, 'manifest.json')
const distProjectConfigPath = path.join(projectRoot, 'dist/build/mp-weixin/project.config.json')

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, 'utf8'))
}

function stableStringify(value) {
  return JSON.stringify(value, null, 2)
}

function compareSection(label, actual, expected, failures) {
  if (stableStringify(actual) !== stableStringify(expected)) {
    failures.push(
      `${label} 不一致\nexpected: ${stableStringify(expected)}\nactual: ${stableStringify(actual)}`
    )
  }
}

if (!fs.existsSync(manifestPath)) {
  console.error(`未找到清单文件: ${manifestPath}`)
  process.exit(1)
}

if (!fs.existsSync(distProjectConfigPath)) {
  console.error(
    `未找到微信小程序产物配置: ${distProjectConfigPath}\n请先执行 npm run build:mp-weixin`
  )
  process.exit(1)
}

const manifest = readJson(manifestPath)
const projectConfig = readJson(distProjectConfigPath)
const mpWeixinConfig = manifest['mp-weixin'] ?? {}
const failures = []
const warnings = []

const expectedAppId = mpWeixinConfig.appid || 'touristappid'

compareSection('projectname', projectConfig.projectname, manifest.name, failures)
compareSection('appid', projectConfig.appid, expectedAppId, failures)
compareSection(
  'compileType',
  projectConfig.compileType,
  mpWeixinConfig.compileType ?? 'miniprogram',
  failures
)
compareSection(
  'packOptions',
  projectConfig.packOptions ?? {},
  mpWeixinConfig.packOptions ?? {},
  failures
)
compareSection(
  'setting',
  projectConfig.setting ?? {},
  mpWeixinConfig.setting ?? {},
  failures
)

if (!mpWeixinConfig.appid) {
  warnings.push(
    'manifest.json 中 mp-weixin.appid 仍为空，构建产物会回退为 touristappid，仅适合本地调试，不可作为正式提审配置。'
  )
}

if (failures.length) {
  console.error('微信小程序配置校验失败:\n')
  console.error(failures.join('\n\n'))
  process.exit(1)
}

console.log('微信小程序配置校验通过。')
console.log(`- manifest: ${manifestPath}`)
console.log(`- project.config.json: ${distProjectConfigPath}`)
console.log(`- appid: ${projectConfig.appid}`)

if (warnings.length) {
  console.warn('\n提示:')
  warnings.forEach((warning) => {
    console.warn(`- ${warning}`)
  })
}
