# F 盘插件目录约定

DSH 的插件分两类，落盘位置不同：

## 1. 本地源码插件（推荐放这里）

把插件源码放在本目录下的子目录，例如：

```
F:\车会美运营\plugins\
  my-plugin\           ← 插件包根目录，必须含 package.json
    package.json
    cordis.patch.yml   ← bundle 类插件
    index.js
```

安装方式：让 agent 用 `plugin_manager` 的 `install_bundle`，target 写成 `link:F:/车会美运营/plugins/my-plugin`。

`link:` 会在 profile 的 `node_modules` 里建一个 junction 指回本目录，**插件实体永远留在 F 盘**，升级就是直接改这里的文件，改完重启 DSH 生效。

## 2. npm 包插件

用 `install_bundle` 直接给包名（如 `@scope/dsh-plugin`）时，DSH 会走 pnpm 下载到 profile 的 `node_modules`（在 C 盘的 `%USERPROFILE%\.dsh\profiles\desktop` 下）。

注意：profile 的 `pnpm-workspace.yaml` 是 `nodeLinker: hoisted`，且 pnpm store 在 F 盘、node_modules 在 C 盘——跨盘无法硬链接，pnpm 会**复制**，同一份包会占两处空间。

所以：体积大的、自己改的插件，一律用第 1 种方式放本目录。

## 迁移提示

- 如果以后把 `DSH_HOME` 整体搬到 F 盘（例如 `F:\dsh-home`），profile 也跟着走，npm 包插件就不再占 C 盘。
- 本目录不要放 `node_modules`，也不需要 `pnpm install`；插件依赖由 DSH 的 profile 解析。
