#!/usr/bin/env python3
"""
验证PDF加密效果
"""

import pikepdf
from pathlib import Path


def check_pdf_encryption(pdf_path: str, user_password: str = None, owner_password: str = None):
    """
    检查PDF加密状态和权限
    """
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        print(f"❌ 文件不存在: {pdf_path}")
        return
    
    print(f"\n{'='*60}")
    print(f"检查文件: {pdf_path.name}")
    print(f"{'='*60}")
    
    try:
        with pikepdf.open(pdf_path) as pdf:
            print(f"❌ 该PDF无需密码即可打开（未加密或用户密码为空）")
            _print_permissions(pdf.allow)
            return
    except pikepdf.PasswordError:
        print(f"✅ 该PDF已加密，需要密码才能打开")
    
    if user_password:
        try:
            with pikepdf.open(pdf_path, password=user_password) as pdf:
                print(f"\n✅ 用户密码验证成功!")
                print(f"   - 是否匹配用户密码: {pdf.user_password_matched}")
                print(f"   - 是否匹配拥有者密码: {pdf.owner_password_matched}")
                _print_permissions(pdf.allow)
        except pikepdf.PasswordError:
            print(f"\n❌ 用户密码错误!")
    
    if owner_password:
        try:
            with pikepdf.open(pdf_path, password=owner_password) as pdf:
                print(f"\n✅ 拥有者密码验证成功!")
                print(f"   - 是否匹配用户密码: {pdf.user_password_matched}")
                print(f"   - 是否匹配拥有者密码: {pdf.owner_password_matched}")
                _print_permissions(pdf.allow)
        except pikepdf.PasswordError:
            print(f"\n❌ 拥有者密码错误!")


def _print_permissions(perms):
    """
    打印权限设置
    """
    print(f"\n当前权限设置（以PDF查看器实际执行为准）:")
    print(f"  {'权限项':<30} {'状态':<10}")
    print(f"  {'-'*40}")
    print(f"  {'高质量打印 (print_highres)':<30} {'✅ 允许' if perms.print_highres else '❌ 禁止'}")
    print(f"  {'低质量打印 (print_lowres)':<30} {'✅ 允许' if perms.print_lowres else '❌ 禁止'}")
    print(f"  {'内容提取/复制 (extract)':<30} {'✅ 允许' if perms.extract else '❌ 禁止'}")
    print(f"  {'文档修改 (modify_other)':<30} {'✅ 允许' if perms.modify_other else '❌ 禁止'}")
    print(f"  {'页面操作 (modify_assembly)':<30} {'✅ 允许' if perms.modify_assembly else '❌ 禁止'}")
    print(f"  {'注释修改 (modify_annotation)':<30} {'✅ 允许' if perms.modify_annotation else '❌ 禁止'}")
    print(f"  {'表单填写 (modify_form)':<30} {'✅ 允许' if perms.modify_form else '❌ 禁止'}")
    print(f"  {'辅助功能访问 (accessibility)':<30} {'✅ 允许' if perms.accessibility else '❌ 禁止'}")


def main():
    print("="*60)
    print("PDF加密验证工具")
    print("="*60)
    
    encrypted_dir = Path('./encrypted')
    test_dir = Path('./test_pdfs')
    
    if encrypted_dir.exists():
        print(f"\n加密文件目录: {encrypted_dir.absolute()}")
        encrypted_files = list(encrypted_dir.glob('*.pdf'))
        print(f"找到 {len(encrypted_files)} 个加密文件:")
        for f in encrypted_files:
            print(f"  - {f.name}")
        
        print(f"\n{'='*60}")
        print("验证加密状态")
        print("="*60)
        
        for pdf_file in encrypted_files:
            check_pdf_encryption(
                str(pdf_file),
                user_password="contract2026",
                owner_password="admin@2026"
            )
    
    print(f"\n{'='*60}")
    print("重要说明")
    print("="*60)
    print("""
1. 密码保护验证：
   - 加密后的PDF在打开时会要求输入用户密码
   - 用户密码: contract2026 或 user123
   - 拥有者密码: admin@2026 或 owner456

2. 权限限制说明：
   - 默认设置：禁止打印、禁止复制、禁止修改
   - 这些权限限制依赖PDF查看器来执行
   - 使用用户密码打开时，权限限制生效
   - 使用拥有者密码打开时，可以获得完整权限

3. 测试建议：
   - 用系统自带的PDF阅读器（如Preview、Adobe Reader）打开加密文件
   - 验证是否需要输入密码
   - 尝试复制文本（应该无法复制）
   - 尝试打印（打印按钮应该变灰或无法使用）
   - 对比原始未加密PDF，验证区别
""")
    
    original_files = list(test_dir.glob('*.pdf'))
    if original_files:
        print(f"\n原始未加密PDF位置: {test_dir.absolute()}")
        print("可用于对比测试")


if __name__ == '__main__':
    main()
