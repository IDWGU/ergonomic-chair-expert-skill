#!/bin/bash
# 人体工学椅专家Skill一键发布脚本
# 自动发布到GitHub并配置所有自动化功能

set -e

echo "🚀 人体工学椅专家Skill一键发布"
echo "========================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

log_info() {
    echo -e "ℹ️  $1"
}

# 检查Git状态
check_git_status() {
    log_info "检查Git状态..."
    
    if [ ! -d ".git" ]; then
        log_error "当前目录不是Git仓库"
        echo "正在初始化Git仓库..."
        git init
        git add .
        git commit -m "Initial commit: Ergonomic Chair Expert Skill"
        log_success "Git仓库初始化完成"
    fi
    
    # 检查是否有未提交的更改
    if [ -n "$(git status --porcelain)" ]; then
        log_warning "检测到未提交的更改"
        git add .
        git commit -m "Auto commit before publish"
        log_success "未提交的更改已提交"
    fi
}

# 检查GitHub CLI
check_github_cli() {
    log_info "检查GitHub CLI..."
    
    if command -v gh &> /dev/null; then
        log_success "GitHub CLI (gh) 已安装"
        
        # 检查登录状态
        if gh auth status &> /dev/null; then
            log_success "GitHub CLI 已登录"
            return 0
        else
            log_error "GitHub CLI 未登录"
            echo "请运行以下命令登录："
            echo "  gh auth login"
            return 1
        fi
    else
        log_error "GitHub CLI (gh) 未安装"
        echo ""
        echo "请安装GitHub CLI："
        echo ""
        echo "macOS:"
        echo "  brew install gh"
        echo ""
        echo "Linux:"
        echo "  sudo apt install gh   # Debian/Ubuntu"
        echo "  sudo yum install gh   # RHEL/Fedora"
        echo ""
        echo "Windows:"
        echo "  winget install GitHub.cli"
        echo ""
        echo "安装后运行 'gh auth login' 进行登录"
        return 1
    fi
}

# 使用GitHub CLI创建仓库
create_github_repo_cli() {
    local repo_name=$1
    
    log_info "使用GitHub CLI创建仓库: $repo_name"
    
    gh repo create "$repo_name" \
        --description "人体工学椅专家Skill - 基于B站视频深度分析的智能推荐系统" \
        --public \
        --source=. \
        --remote=origin \
        --push
    
    log_success "GitHub仓库创建并推送完成"
}

# 手动创建仓库指南
create_github_repo_manual() {
    local repo_name=$1
    
    log_info "手动创建GitHub仓库"
    
    echo ""
    echo "请按照以下步骤操作："
    echo "1. 打开 https://github.com/new"
    echo "2. 仓库名称: $repo_name"
    echo "3. 描述: 人体工学椅专家Skill - 基于B站视频深度分析的智能推荐系统"
    echo "4. 选择公开 (Public)"
    echo "5. 不要初始化 README、.gitignore 或 LICENSE（本地已有）"
    echo "6. 点击创建仓库"
    echo ""
    read -p "创建完成后按回车键继续..." -n 1 -r
    echo
    
    # 添加远程仓库
    read -p "请输入您的GitHub用户名: " github_username
    git remote add origin "https://github.com/$github_username/$repo_name.git"
    git push -u origin main
    
    log_success "已推送到GitHub仓库"
}

# 配置GitHub Actions
setup_github_actions() {
    log_info "配置GitHub Actions..."
    
    # 检查是否已设置远程仓库
    if ! git remote get-url origin &> /dev/null; then
        log_error "未设置远程仓库"
        return 1
    fi
    
    # 推送以触发Actions
    git push origin main
    
    log_success "GitHub Actions已触发，请查看仓库的Actions页面"
}

# 创建第一个Release
create_first_release() {
    log_info "创建第一个Release..."
    
    # 创建标签
    git tag v1.0.0
    git push origin v1.0.0
    
    log_success "已创建 v1.0.0 标签，GitHub Actions将自动创建Release"
}

# 显示完成信息
show_completion() {
    local repo_name=$1
    
    log_success "🎉 发布完成！"
    echo ""
    echo "📊 项目信息："
    echo "  - 仓库: https://github.com/$repo_name"
    echo "  - Actions: https://github.com/$repo_name/actions"
    echo "  - Releases: https://github.com/$repo_name/releases"
    echo ""
    echo "🚀 下一步操作："
    echo "1. 检查GitHub Actions运行状态"
    echo "2. 查看Release是否自动创建"
    echo "3. 更新README中的仓库链接（如果需要）"
    echo "4. 邀请协作者（如果需要）"
    echo ""
    echo "💡 温馨提示："
    echo "- 本项目已配置自动化测试和发布流水线"
    echo "- 打标签会自动触发Release创建"
    echo "- 所有代码更改都会自动运行测试"
}

# 主函数
main() {
    echo ""
    
    # 检查Git状态
    check_git_status
    
    # 获取仓库名称
    local repo_name="ergonomic-chair-expert-skill"
    read -p "请输入GitHub仓库名称 (默认: $repo_name): " input_name
    if [ -n "$input_name" ]; then
        repo_name="$input_name"
    fi
    
    # 选择发布方式
    echo ""
    echo "请选择发布方式："
    echo "1. 使用GitHub CLI（推荐，需已安装并登录）"
    echo "2. 手动配置"
    echo ""
    read -p "请选择 (1/2): " -n 1 -r
    echo
    
    case $REPLY in
        1)
            if check_github_cli; then
                create_github_repo_cli "$repo_name"
                setup_github_actions
                create_first_release
                show_completion "$repo_name"
            else
                log_error "无法使用GitHub CLI，请尝试手动配置"
                create_github_repo_manual "$repo_name"
                setup_github_actions
                create_first_release
                show_completion "$repo_name"
            fi
            ;;
        2)
            create_github_repo_manual "$repo_name"
            setup_github_actions
            create_first_release
            show_completion "$repo_name"
            ;;
        *)
            log_error "无效选择"
            exit 1
            ;;
    esac
}

# 运行主函数
main