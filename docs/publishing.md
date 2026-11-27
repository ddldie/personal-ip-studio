# 发布到 GitHub

建议仓库名：`personal-ip-studio`。

建议简介：`中文个人 IP 创作 Agent Skill：角色六案、14 张品牌视觉、GIF 与离线看图册。`

建议 topics：`agent-skills`、`character-design`、`brand-identity`、`gif`、`python`。

## 首次发布

1. 检查发布包的全部文件，并运行 README 中的检查命令。
2. 在自己的 GitHub 账号下创建空仓库。用于公开开源时选择 Public，保留项目自带的 README 和 MIT 许可，不重复自动生成。
3. 将发布包解压，上传仓库目录内的文件并保留目录层级；包括 `.github`、`.gitignore` 和 `.gitattributes`。网页方式若漏掉隐藏文件，可改用 Git 客户端。
4. 使用本人账号完成真实提交。启用邮箱隐私，避免公开私人邮箱。
5. 查看 Actions 是否通过，再按实际验证结果创建 `v0.1.0` Release，可附上打包脚本生成的 ZIP。

若使用 Git 命令，先在本机配置本人选择公开的作者名称和 GitHub noreply 邮箱。不要复制其他人的身份，不要把令牌写在 remote URL 里。空仓库的一般流程如下，仓库 URL 替换为你实际创建的地址：

```bash
git init -b main
git status
git add .
git diff --cached --stat
git commit -m "Initial public release of Personal IP Studio"
git branch -M main
git remote add origin <YOUR_REPOSITORY_URL>
git push -u origin main
```

## 持续维护

根据真实使用反馈修复问题；公开记录复现步骤、兼容范围和修复结果。对有实际价值的外部 PR 进行评审和合并，发布确有变化的版本。不要为了活动数字制造提交、PR、依赖或用户。

开源项目的发布与活动资格是不同的事。项目可以形成可核查的公开工作记录，能否参加某个计划仍以该计划的完整规则和审核为准。
