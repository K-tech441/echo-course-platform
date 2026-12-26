# DSH 初始化提示（可粘贴给 DSH agent）

把下面整段粘贴到 DSH 对话中：

```text
你正在初始化 Echo Course Platform（release 目录：<release 绝对路径>）。

请按顺序检查，不要修改无关的 profile 或插件：

1. 查看 release 中的 README.md / INSTALL.md，确认插件、content、courses、packs 存在。
2. 检查 DSH profile（默认 %USERPROFILE%\.dsh\profiles\desktop）：
   - package.json 的 dependencies 是否含 @local/dsh-echo；
   - dsh.profile.bundles 是否含 @local/dsh-echo；
   - node_modules\@local\dsh-echo 是否指向 release 的 plugin/；
   - plugin/cordis.patch.yml 的 repo 是否指向 release 的 content/，python 是否指向可用解释器。
3. 如果上述未完成，请运行 release 的 install.ps1（必要时用 -Profile / -Python），并备份 package.json。
4. 检查 Python（DSH runtime 自带）和以下路径：
   - ECHO_LEAN_PROJECT 或 content 中 manifest.json 的 lean_project；
   - ECHO_MATHLIB 或对应 Mathlib 目录。
   如果 Lean/Mathlib 未安装，不要尝试下载 10GB 依赖；只报告缺失并引用 README 的官方链接，让用户决定。
5. 检查课程数据：
   - content/courses/index.json
   - content/courses/measure-theory.json
   - content/packs/validation/catalog.json
   报告课程数、module 数、audit 状态。
6. 检查课程页路由：/plugins/echo/ 与 /api/courses、/api/course?course=measure-theory、/api/beta/catalog。
7. 汇报：已安装/缺失项、需要用户执行的下一步、是否需要重启 DSH。
```

注意：这是初始化检查提示，不是课程内容生成提示。不要在这个会话里直接改 `courses`、`packs` 或写入用户进度。
