# kid-basketball 前端

## 微信小程序构建约束

- 微信小程序配置以根目录 `manifest.json` 为准，`dist/build/mp-weixin/project.config.json` 为构建产物，不要直接手改。
- `src/manifest.json` 保持与根目录配置同步，避免 IDE 或迁移脚本读取到旧配置。
- 执行 `npm run build:mp-weixin` 后，可用 `npm run verify:mp-weixin-config` 校验 `manifest.json` 与 `project.config.json` 的关键字段是否一致。
- `mp-weixin.appid` 为空时，`project.config.json` 会回退为 `touristappid`，仅适合本地调试；正式联调、预览和提审前必须替换为真实微信小程序 AppID。

## 常用命令

```bash
npm run dev:mp-weixin
npm run build:mp-weixin
npm run verify:mp-weixin-config
```
