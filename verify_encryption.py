#!/usr/bin/env python3
"""
PDF加密验证工具 v2.1

功能:
- 验证PDF加密状态
- 测试密码正确性（同时显示用户和拥有者两种匹配状态）
- 显示详细权限设置
- 支持手动指定密码
- 支持密码列表尝试
- 支持递归扫描目录
- 详细错误信息（文件损坏、格式不对等）
"""

import argparse
import glob
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple

import pikepdf


def analyze_pdf_file(pdf_path: Path) -> Tuple[Dict[str, Any], Optional[str]]:
    """
    详细分析PDF文件，检查格式和可能的问题
    
    Args:
        pdf_path: PDF文件路径
    
    Returns:
        (文件信息dict, 错误信息或None)
    """
    info = {
        'path': pdf_path,
        'name': pdf_path.name,
        'size_bytes': 0,
        'size_mb': 0.0,
        'modified': None,
        'exists': False,
        'is_file': False,
        'can_read': False,
        'has_pdf_header': False,
        'pdf_version': None,
        'is_encrypted': False,
        'requires_password': False,
    }
    
    if not pdf_path.exists():
        return info, f"文件不存在: {pdf_path}"
    
    info['exists'] = True
    
    if not pdf_path.is_file():
        return info, f"不是文件（可能是目录）: {pdf_path}"
    
    info['is_file'] = True
    
    stat = pdf_path.stat()
    info['size_bytes'] = stat.st_size
    info['size_mb'] = stat.st_size / (1024 * 1024)
    info['modified'] = datetime.fromtimestamp(stat.st_mtime)
    
    if info['size_bytes'] == 0:
        return info, "文件为空（0字节）"
    
    try:
        with open(pdf_path, 'rb') as f:
            header = f.read(10)
            info['can_read'] = True
            
            if not header.startswith(b'%PDF-'):
                info['has_pdf_header'] = False
                return info, f"文件格式不正确（缺少PDF头部标识 %PDF-），实际头部: {header[:20]}"
            
            info['has_pdf_header'] = True
            
            if len(header) >= 8:
                try:
                    version_bytes = header[5:8]
                    info['pdf_version'] = version_bytes.decode('ascii', errors='replace')
                except Exception:
                    info['pdf_version'] = '未知'
                    
    except PermissionError as e:
        return info, f"权限不足，无法读取文件: {str(e)}"
    except IOError as e:
        return info, f"文件读取错误: {str(e)}"
    except Exception as e:
        return info, f"文件检查时发生未知错误: {str(e)}"
    
    try:
        with pikepdf.open(pdf_path) as pdf:
            info['is_encrypted'] = False
            info['requires_password'] = False
            info['can_open_no_password'] = True
            return info, None
    except pikepdf.PasswordError:
        info['is_encrypted'] = True
        info['requires_password'] = True
        info['can_open_no_password'] = False
        return info, None
    except pikepdf.PdfError as e:
        error_str = str(e).lower()
        if 'corrupt' in error_str or 'damaged' in error_str:
            return info, f"PDF文件损坏: {str(e)}"
        elif 'unsupported' in error_str:
            return info, f"不支持的PDF格式: {str(e)}"
        elif 'encryption' in error_str:
            return info, f"加密相关错误: {str(e)}"
        else:
            return info, f"PDF处理错误: {str(e)}"
    except Exception as e:
        return info, f"打开PDF时发生未知错误 ({type(e).__name__}): {str(e)}"


def try_password_with_details(
    pdf_path: Path, 
    password: str
) -> Tuple[bool, bool, bool, Optional[Dict[str, Any]], Optional[str]]:
    """
    尝试用指定密码打开PDF，返回详细信息
    
    Args:
        pdf_path: PDF文件路径
        password: 要尝试的密码
    
    Returns:
        (是否成功, 是否匹配用户密码, 是否匹配拥有者密码, 权限信息dict, 错误信息)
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
            
            is_user = pdf.user_password_matched
            is_owner = pdf.owner_password_matched
            
            return True, is_user, is_owner, permissions, None
                
    except pikepdf.PasswordError:
        return False, False, False, None, "密码错误"
    except pikepdf.PdfError as e:
        error_str = str(e).lower()
        if 'corrupt' in error_str or 'damaged' in error_str:
            return False, False, False, None, f"PDF文件损坏: {str(e)}"
        elif 'unsupported' in error_str:
            return False, False, False, None, f"不支持的PDF格式: {str(e)}"
        else:
            return False, False, False, None, f"PDF处理错误: {str(e)}"
    except Exception as e:
        return False, False, False, None, f"未知错误 ({type(e).__name__}): {str(e)}"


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
        description='PDF加密验证工具 v2.1 - 验证PDF加密状态和权限设置',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 验证单个PDF（尝试常用密码）
  python verify_encryption.py -i encrypted.pdf
  
  # 指定密码验证
  python verify_encryption.py -i encrypted.pdf -p mypassword
  
  # 同时指定用户密码和拥有者密码
  python verify_encryption.py -i encrypted.pdf -p user_pass -p owner_pass
  
  # 验证目录中的所有PDF
  python verify_encryption.py -i ./encrypted -p contract2026 -p admin@2026
  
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
    parser.add_argument('--user-password', type=str, default=None,
                        help='指定用户密码（单独测试用户密码）')
    parser.add_argument('--owner-password', type=str, default=None,
                        help='指定拥有者密码（单独测试拥有者密码）')
    parser.add_argument('-r', '--recursive', action='store_true', default=False,
                        help='递归扫描子目录')
    parser.add_argument('--show-all', action='store_true', default=False,
                        help='显示所有PDF信息（包括未加密的）')
    parser.add_argument('--brief', '-b', action='store_true', default=False,
                        help='简要输出模式')
    parser.add_argument('--no-perms', action='store_true', default=False,
                        help='不显示详细权限信息')
    parser.add_argument('--show-matched', action='store_true', default=False,
                        help='显示匹配的密码（默认隐藏）')
    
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
    
    passwords_to_try = []
    if args.user_password:
        passwords_to_try.append(args.user_password)
    if args.owner_password and args.owner_password != args.user_password:
        passwords_to_try.append(args.owner_password)
    if args.password:
        for p in args.password:
            if p not in passwords_to_try:
                passwords_to_try.append(p)
    
    if not passwords_to_try:
        passwords_to_try = common_passwords
    
    print(f"\n{'='*70}")
    print("PDF加密验证工具 v2.1")
    print(f"{'='*70}")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"")
    
    if args.password or args.user_password or args.owner_password:
        print(f"指定密码: {len(passwords_to_try)} 个")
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
        'user_password_matched': 0,
        'owner_password_matched': 0,
        'both_matched': 0,
    }
    
    for idx, pdf_path in enumerate(pdf_files, 1):
        if not args.brief:
            print(f"{'='*70}")
        print(f"[{idx}/{len(pdf_files)}] {pdf_path.name}")
        if not args.brief:
            print(f"    路径: {pdf_path}")
        
        info, error = analyze_pdf_file(pdf_path)
        
        if error:
            print(f"    ❌ 错误: {error}")
            if not args.brief:
                if info['exists']:
                    print(f"    文件信息:")
                    print(f"      - 存在: {'是' if info['exists'] else '否'}")
                    print(f"      - 是文件: {'是' if info['is_file'] else '否'}")
                    print(f"      - 可读取: {'是' if info['can_read'] else '否'}")
                    print(f"      - 有PDF头部: {'是' if info['has_pdf_header'] else '否'}")
                    print(f"      - PDF版本: {info.get('pdf_version', '未知')}")
                    print(f"      - 大小: {info.get('size_bytes', 0)} 字节")
            stats['errors'] += 1
            continue
        
        if not args.brief:
            print(f"    大小: {info['size_mb']:.2f} MB ({info['size_bytes']} 字节)")
            print(f"    修改时间: {info['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
            if info['pdf_version']:
                print(f"    PDF版本: {info['pdf_version']}")
        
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
            matched_user_password = None
            matched_owner_password = None
            
            for pwd_idx, password in enumerate(passwords_to_try, 1):
                success, is_user, is_owner, perms, err = try_password_with_details(pdf_path, password)
                
                if success:
                    if is_user and not found_user:
                        found_user = True
                        user_perms = perms
                        matched_user_password = password
                        if not args.brief:
                            if args.show_matched:
                                print(f"    ✅ 用户密码匹配: {password}")
                            else:
                                print(f"    ✅ 用户密码匹配: {'*' * len(password)}")
                    
                    if is_owner and not found_owner:
                        found_owner = True
                        owner_perms = perms
                        matched_owner_password = password
                        if not args.brief:
                            if args.show_matched:
                                print(f"    ✅ 拥有者密码匹配: {password}")
                            else:
                                print(f"    ✅ 拥有者密码匹配: {'*' * len(password)}")
                    
                    if found_user and found_owner:
                        break
                elif err and err != "密码错误":
                    if not args.brief:
                        print(f"    ⚠️  尝试密码时出错: {err}")
            
            print(f"")
            print(f"    📊 密码匹配状态:")
            print(f"      - 用户密码: {'✅ 已匹配' if found_user else '❌ 未匹配'}")
            print(f"      - 拥有者密码: {'✅ 已匹配' if found_owner else '❌ 未匹配'}")
            
            if found_user:
                stats['user_password_matched'] += 1
            if found_owner:
                stats['owner_password_matched'] += 1
            if found_user and found_owner:
                stats['both_matched'] += 1
            
            if found_user or found_owner:
                stats['password_verified'] += 1
                
                if not args.no_perms:
                    if found_user and user_perms:
                        print(f"")
                        print(f"    [用户密码权限]")
                        print(format_permissions(user_perms))
                    
                    if found_owner and owner_perms:
                        if user_perms != owner_perms or not found_user:
                            print(f"")
                            print(f"    [拥有者密码权限]")
                            print(format_permissions(owner_perms))
                        elif found_user and found_owner and user_perms == owner_perms:
                            print(f"")
                            print(f"    ℹ️  用户密码和拥有者密码的权限设置相同")
            else:
                stats['password_failed'] += 1
                print(f"")
                print(f"    ❌ 密码验证失败（尝试了 {len(passwords_to_try)} 个密码）")
                if args.password or args.user_password or args.owner_password:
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
    print(f"密码验证详情:")
    print(f"  成功验证: {stats['password_verified']} 个")
    print(f"    - 用户密码匹配: {stats['user_password_matched']} 个")
    print(f"    - 拥有者密码匹配: {stats['owner_password_matched']} 个")
    print(f"    - 两者都匹配: {stats['both_matched']} 个")
    print(f"  验证失败: {stats['password_failed']} 个")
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
