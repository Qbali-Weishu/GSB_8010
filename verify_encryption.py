#!/usr/bin/env python3
"""
PDF加密验证工具 v2.0

功能:
- 验证PDF加密状态
- 测试密码正确性
- 显示详细权限设置
- 支持手动指定密码
- 支持密码列表尝试
- 支持递归扫描目录
"""

import argparse
import glob
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple

import pikepdf


def get_pdf_info(pdf_path: Path) -> Dict[str, Any]:
    """
    获取PDF基本信息（不打开加密内容）
    """
    info = {
        'path': pdf_path,
        'name': pdf_path.name,
        'size_bytes': 0,
        'size_mb': 0.0,
        'modified': None,
        'is_encrypted': False,
        'requires_password': False,
    }
    
    if pdf_path.exists():
        stat = pdf_path.stat()
        info['size_bytes'] = stat.st_size
        info['size_mb'] = stat.st_size / (1024 * 1024)
        info['modified'] = datetime.fromtimestamp(stat.st_mtime)
        
        try:
            with pikepdf.open(pdf_path) as pdf:
                info['is_encrypted'] = False
                info['requires_password'] = False
                info['can_open_no_password'] = True
        except pikepdf.PasswordError:
            info['is_encrypted'] = True
            info['requires_password'] = True
            info['can_open_no_password'] = False
        except Exception as e:
            info['error'] = str(e)
    
    return info


def try_password(pdf_path: Path, password: str) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
    """
    尝试用指定密码打开PDF
    
    Returns:
        (是否成功, 密码类型: 'user'/'owner'/None, 权限信息dict)
    """
    try:
        with pikepdf.open(pdf_path, password=password) as pdf:
            permissions = {
                'print_highres': pdf.allow.print_highres,
                'print_lowres': pdf.allow.print_lowres,
                'modify_annotation': pdf.allow.modify_annotation,
                'modify_assembly': pdf.allow.modify_assembly,
                'modify_form': pdf.allow.modify_form,
                'modify_other': pdf.allow.modify_other,
                'extract': pdf.allow.extract,
                'accessibility': pdf.allow.accessibility,
            }
            
            if pdf.owner_password_matched:
                return True, 'owner', permissions
            elif pdf.user_password_matched:
                return True, 'user', permissions
            else:
                return True, 'unknown', permissions
                
    except pikepdf.PasswordError:
        return False, None, None
    except Exception as e:
        return False, None, {'error': str(e)}


def format_permissions(perms: Dict[str, bool]) -> str:
    """
    格式化权限信息为可读字符串
    """
    lines = []
    lines.append(f"  {'权限项':<30} {'状态':<10}")
    lines.append(f"  {'-'*40}")
    
    perm_map = [
        ('print_highres', '高质量打印'),
        ('print_lowres', '低质量打印'),
        ('extract', '内容提取/复制'),
        ('modify_other', '文档修改'),
        ('modify_assembly', '页面操作'),
        ('modify_annotation', '注释修改'),
        ('modify_form', '表单填写'),
        ('accessibility', '辅助功能访问'),
    ]
    
    for key, label in perm_map:
        status = '✅ 允许' if perms.get(key, False) else '❌ 禁止'
        lines.append(f"  {label + ' (' + key + ')':<30} {status:<10}")
    
    return '\n'.join(lines)


def find_pdfs(paths: List[str], recursive: bool = False) -> List[Path]:
    """
    查找所有PDF文件
    """
    pdf_files = []
    
    for pattern in paths:
        if '*' in pattern or '?' in pattern:
            matched = glob.glob(pattern, recursive=recursive)
            for m in matched:
                p = Path(m)
                if p.is_file() and p.suffix.lower() == '.pdf':
                    pdf_files.append(p)
        else:
            path = Path(pattern)
            if path.is_file():
                if path.suffix.lower() == '.pdf':
                    pdf_files.append(path)
            elif path.is_dir():
                if recursive:
                    found = list(path.rglob('*.pdf'))
                else:
                    found = list(path.glob('*.pdf'))
                pdf_files.extend(found)
    
    pdf_files = sorted(set(pdf_files), key=str)
    return pdf_files


def main():
    parser = argparse.ArgumentParser(
        description='PDF加密验证工具 v2.0 - 验证PDF加密状态和权限设置',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 验证单个PDF（尝试常用密码）
  python verify_encryption.py -i encrypted.pdf
  
  # 指定密码验证
  python verify_encryption.py -i encrypted.pdf -p mypassword
  
  # 指定多个密码尝试
  python verify_encryption.py -i encrypted.pdf -p pass1 -p pass2 -p pass3
  
  # 验证目录中的所有PDF
  python verify_encryption.py -i ./encrypted -p contract2026
  
  # 递归扫描子目录
  python verify_encryption.py -i ./docs -r -p mypassword
  
  # 显示详细信息（包括未加密文件）
  python verify_encryption.py -i ./test_pdfs --show-all
        '''
    )
    
    parser.add_argument('-i', '--input', nargs='+', required=True,
                        help='输入PDF文件/目录路径（可多个，支持通配符）')
    parser.add_argument('-p', '--password', action='append', default=[],
                        help='尝试的密码（可多次使用，按顺序尝试）')
    parser.add_argument('-r', '--recursive', action='store_true', default=False,
                        help='递归扫描子目录')
    parser.add_argument('--show-all', action='store_true', default=False,
                        help='显示所有PDF信息（包括未加密的）')
    parser.add_argument('--brief', '-b', action='store_true', default=False,
                        help='简要输出模式')
    parser.add_argument('--no-perms', action='store_true', default=False,
                        help='不显示详细权限信息')
    
    args = parser.parse_args()
    
    common_passwords = [
        '',
        'password',
        '123456',
        'admin',
        'test',
        'user123',
        'owner123',
        'contract2026',
        'admin@2026',
    ]
    
    passwords_to_try = args.password if args.password else common_passwords
    
    print(f"\n{'='*70}")
    print("PDF加密验证工具 v2.0")
    print(f"{'='*70}")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"")
    
    if args.password:
        print(f"指定密码: {len(args.password)} 个")
    else:
        print(f"使用常用密码列表: {len(common_passwords)} 个")
    print(f"")
    
    print("正在查找PDF文件...")
    pdf_files = find_pdfs(args.input, args.recursive)
    
    if not pdf_files:
        print("❌ 未找到任何PDF文件")
        sys.exit(1)
    
    print(f"✅ 找到 {len(pdf_files)} 个PDF文件")
    print(f"")
    
    stats = {
        'total': len(pdf_files),
        'encrypted': 0,
        'unencrypted': 0,
        'password_verified': 0,
        'password_failed': 0,
        'errors': 0,
    }
    
    for idx, pdf_path in enumerate(pdf_files, 1):
        if not args.brief:
            print(f"{'='*70}")
        print(f"[{idx}/{len(pdf_files)}] {pdf_path.name}")
        if not args.brief:
            print(f"    路径: {pdf_path}")
        
        info = get_pdf_info(pdf_path)
        
        if 'error' in info:
            print(f"    ❌ 无法读取: {info['error']}")
            stats['errors'] += 1
            continue
        
        if not args.brief:
            print(f"    大小: {info['size_mb']:.2f} MB ({info['size_bytes']} 字节)")
            print(f"    修改时间: {info['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
        
        if info['requires_password']:
            print(f"    🔒 状态: 已加密（需要密码）")
            stats['encrypted'] += 1
            
            if not args.brief:
                print(f"")
                print(f"    正在尝试密码...")
            
            found_user = False
            found_owner = False
            user_perms = None
            owner_perms = None
            
            for pwd_idx, password in enumerate(passwords_to_try, 1):
                success, pwd_type, perms = try_password(pdf_path, password)
                
                if success:
                    if pwd_type == 'user':
                        found_user = True
                        user_perms = perms
                        if not args.brief:
                            print(f"    ✅ 用户密码匹配: {'*' * len(password)}")
                    elif pwd_type == 'owner':
                        found_owner = True
                        owner_perms = perms
                        if not args.brief:
                            print(f"    ✅ 拥有者密码匹配: {'*' * len(password)}")
                    
                    if found_user and found_owner:
                        break
            
            if found_user or found_owner:
                stats['password_verified'] += 1
                
                if not args.no_perms:
                    if user_perms:
                        print(f"")
                        print(f"    [用户密码权限]")
                        print(format_permissions(user_perms))
                    
                    if owner_perms and owner_perms != user_perms:
                        print(f"")
                        print(f"    [拥有者密码权限]")
                        print(format_permissions(owner_perms))
            else:
                stats['password_failed'] += 1
                print(f"    ❌ 密码验证失败（尝试了 {len(passwords_to_try)} 个密码）")
                if args.password:
                    print(f"       提示: 请检查指定的密码是否正确")
                else:
                    print(f"       提示: 使用 -p 参数指定正确的密码")
        else:
            if args.show_all:
                print(f"    🔓 状态: 未加密（可直接打开）")
                stats['unencrypted'] += 1
                
                if not args.no_perms:
                    try:
                        with pikepdf.open(pdf_path) as pdf:
                            perms = {
                                'print_highres': pdf.allow.print_highres,
                                'print_lowres': pdf.allow.print_lowres,
                                'modify_annotation': pdf.allow.modify_annotation,
                                'modify_assembly': pdf.allow.modify_assembly,
                                'modify_form': pdf.allow.modify_form,
                                'modify_other': pdf.allow.modify_other,
                                'extract': pdf.allow.extract,
                                'accessibility': pdf.allow.accessibility,
                            }
                            print(f"")
                            print(f"    [当前权限（未加密PDF允许所有操作）]")
                            print(format_permissions(perms))
                    except Exception as e:
                        print(f"    ⚠️  无法读取权限: {e}")
            else:
                print(f"    🔓 状态: 未加密（使用 --show-all 查看详情）")
                stats['unencrypted'] += 1
        
        if not args.brief:
            print(f"")
    
    print(f"\n{'='*70}")
    print("验证摘要")
    print(f"{'='*70}")
    print(f"总计文件: {stats['total']} 个")
    print(f"已加密: {stats['encrypted']} 个")
    print(f"未加密: {stats['unencrypted']} 个")
    print(f"")
    print(f"密码验证:")
    print(f"  成功: {stats['password_verified']} 个")
    print(f"  失败: {stats['password_failed']} 个")
    print(f"  错误: {stats['errors']} 个")
    
    print(f"\n{'='*70}")
    print("测试建议")
    print(f"{'='*70}")
    print("""
为了完整验证PDF加密效果，请手动进行以下测试：

1. 密码保护验证：
   - 用PDF阅读器（如Preview、Adobe Reader）打开加密文件
   - 验证是否弹出密码输入框
   - 输入正确密码后能否正常打开

2. 权限限制验证：
   - 使用用户密码打开（不是拥有者密码）
   - 尝试选择文本并复制（应该无法复制）
   - 尝试打印（打印按钮应该变灰或提示无权限）
   - 尝试保存或修改（应该被阻止）

3. 对比测试：
   - 打开原始未加密PDF（./test_pdfs/目录）
   - 对比打印和复制功能是否正常

4. 拥有者密码测试：
   - 使用拥有者密码打开
   - 验证是否拥有完整权限
""")
    
    if stats['password_failed'] > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()
