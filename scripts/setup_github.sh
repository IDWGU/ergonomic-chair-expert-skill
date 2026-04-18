#!/bin/bash
# GitHub仓库设置脚本
# 用于将本地项目推送到GitHub并配置自动化工作流

set -e

echo "🚀 人体工学椅专家Skill - GitHub仓库设置"
echo "========================================"

# 检查git是否已初始化
if [ ! -d ".git" ]; then
    echo "❌ 当前目录不是git仓库，请先运行 'git init'"
    exit 1
fi

# 检查是否有未提交的更改
if [ -n "$(git status --porcelain)" ]; then
    echo "⚠️  检测到未提交的更改，建议先提交更改"
    read -p "是否继续？(y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查GitHub CLI是否安装
if command -v gh &> /dev/null; then
    echo "✅ GitHub CLI (gh) 已安装"
    
    # 检查是否已登录
    if gh auth status &> /dev/null; then
        echo "✅ GitHub CLI 已登录"
    else
        echo "❌ GitHub CLI 未登录，请先运行 'gh auth login'"
        exit 1
    fi
    
    # 创建GitHub仓库
    echo "📦 创建GitHub仓库..."
    read -p "请输入仓库名称 (默认: ergonomic-chair-expert-skill): " repo_name
    repo_name=${repo_name:-ergonomic-chair-expert-skill}
    
    read -p "请输入仓库描述 (默认: 人体工学椅专家Skill - 基于B站视频深度分析的智能推荐系统): " repo_description
    repo_description=${repo_description:-"人体工学椅专家Skill - 基于B站视频深度分析的智能推荐系统"}
    
    read -p "是否设置为私有仓库？(y/n, 默认: n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        repo_visibility="--private"
    else
        repo_visibility="--public"
    fi
    
    # 创建仓库
    gh repo create "$repo_name" \
        --description "$repo_description" \
        $repo_visibility \
        --source=. \
        --remote=origin \
        --push
    
    echo "✅ GitHub仓库创建并推送完成！"
    
else
    echo "⚠️  GitHub CLI (gh) 未安装，使用手动配置"
    echo ""
    echo "请按照以下步骤操作："
    echo "1. 在 GitHub 上创建新仓库: https://github.com/new"
    echo "2. 仓库名称建议: ergonomic-chair-expert-skill"
    echo "3. 描述: 人体工学椅专家Skill - 基于B站视频深度分析的智能推荐系统"
    echo "4. 选择公开或私有"
    echo "5. 不要初始化 README、.gitignore 或 LICENSE（因为本地已有）"
    echo ""
    echo "然后运行以下命令："
    echo "  git remote add origin https://github.com/你的用户名/$repo_name.git"
    echo "  git push -u origin main"
    echo ""
    read -p "按回车键继续查看仓库URL..." -n 1 -r
    echo
fi

# 设置GitHub Actions secrets（如果需要）
echo ""
echo "🔐 配置GitHub Actions Secrets（可选）"
echo "如果项目需要访问B站API或其他外部服务，可以设置secrets："
echo "  gh secret set BILIBILI_SESSDATA --repo <仓库名>"
echo "  gh secret set BILIBILI_CSRF --repo <仓库名>"
echo ""
echo "📈 启用GitHub Pages（可选）"
echo "如果需要文档网站，可以在仓库设置中启用GitHub Pages，选择main分支/docs目录"
echo ""
echo "🎉 设置完成！"
echo "仓库URL: https://github.com/$(gh repo view --json nameWithOwner -q '.nameWithOwner' 2>/dev/null || echo "你的用户名/仓库名")"
echo ""
echo "下一步："
echo "1. 检查GitHub Actions运行状态"
echo "2. 更新README中的链接（如果仓库名不同）"
echo "3. 邀请协作者（如果需要）"
echo "4. 创建第一个release版本"