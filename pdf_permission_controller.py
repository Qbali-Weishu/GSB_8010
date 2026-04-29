#!/usr/bin/env python3
"""
PDF权限控制器 - 批量加密PDF并设置权限
支持AES-128和AES-256加密，可设置打印、复制、修改等权限
"""

import argparse
import os
import sys
from pathlib import Path

import pikepdf
from pikepdf import Encryption, Permissions


def create_permissions(
    allow_print: bool = False,
    allow_copy: bool = False,
    allow_modify: bool = False,
    allow_annotations: bool = False,
    allow_form_filling: bool = False,
    allow_accessibility: bool = True
) -> Permissions:
    """
    创建权限设置对象
    
    Args:
        allow_print: 允许打印（包括低质量和高质量）
        allow_copy: 允许复制文本和图像
        allow_modify: 允许修改文档内容
        allow_annotations: 允许添加或修改注释
        allow_form_filling: 允许填写表单
        allow_accessibility: 允许辅助功能访问（默认True）
    
    Returns:
        Permissions对象
    """
    return Permissions(
        print_lowres=allow_print,
        print_highres=allow_print,
        modify_annotation=allow_annotations,
        modify_assembly=allow_modify,
        modify_form=allow_form_filling,
        modify_other=allow_modify,
        extract=allow_copy,
        accessibility=allow_accessibility
    )


def encrypt_pdf(
    input_path: str,
    output_path: str,
    user_password: str = "",
    owner_password: str = "",
    permissions: Permissions = None,
    encryption_level: str = "AES-256"
) -> bool:
    """
    加密单个PDF文件
    
    Args:
        input_path: 输入PDF文件路径
        output_path: 输出PDF文件路径
        user_password: 用户密码（打开PDF时需要）
        owner_password: 拥有者密码（可修改权限）
        permissions: 权限设置
        encryption_level: 加密级别 ("AES-128" 或 "AES-256")
    
    Returns:
        是否成功
    """
    try:
        input_path = Path(input_path)
        output_path = Path(output_path)
        
        if not input_path.exists():
            print(f"错误: 输入文件不存在: {input_path}")
            return False
        
        if not input_path.suffix.lower() == '.pdf':
            print(f"错误: 输入文件不是PDF: {input_path}")
            return False
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with pikepdf.open(input_path) as pdf:
            if permissions is None:
                permissions = create_permissions()
            
            R_value = 6 if encryption_level == "AES-256" else 4
            
            encryption = Encryption(
                user=user_password,
                owner=owner_password,
                allow=permissions,
                R=R_value
            )
            
            pdf.save(output_path, encryption=encryption)
        
        print(f"✅ 加密成功: {input_path} -> {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ 加密失败: {input_path}")
        print(f"   错误信息: {str(e)}")
        return False


def batch_encrypt(
    input_files: list,
    output_dir: str,
    user_password: str = "",
    owner_password: str = "",
    permissions: Permissions = None,
    encryption_level: str = "AES-256"
) -> dict:
    """
    批量加密PDF文件
    
    Args:
        input_files: 输入PDF文件路径列表
        output_dir: 输出目录
        user_password: 用户密码
        owner_password: 拥有者密码
        permissions: 权限设置
        encryption_level: 加密级别
    
    Returns:
        处理结果统计
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = {
        'total': len(input_files),
        'success': 0,
        'failed': 0,
        'failed_files': []
    }
    
    for input_file in input_files:
        input_path = Path(input_file)
        output_file = output_dir / input_path.name
        
        success = encrypt_pdf(
            input_path=str(input_path),
            output_path=str(output_file),
            user_password=user_password,
            owner_password=owner_password,
            permissions=permissions,
            encryption_level=encryption_level
        )
        
        if success:
            results['success'] += 1
        else:
            results['failed'] += 1
            results['failed_files'].append(str(input_path))
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description='PDF权限控制器 - 加密PDF并设置权限限制',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 基本加密（禁止打印和复制）
  python pdf_permission_controller.py -i input.pdf -o output.pdf -p user123 -o owner456
  
  # 允许打印但禁止复制
  python pdf_permission_controller.py -i input.pdf -o output.pdf --allow-print --no-allow-copy
  
  # 批量处理目录中的所有PDF
  python pdf_permission_controller.py -i ./docs/*.pdf -d ./encrypted -p user123
  
  # 使用AES-128加密
  python pdf_permission_controller.py -i input.pdf -o output.pdf -e AES-128
        '''
    )
    
    parser.add_argument('-i', '--input', nargs='+', required=True,
                        help='输入PDF文件路径（可多个，支持通配符）')
    parser.add_argument('-o', '--output', type=str,
                        help='输出PDF文件路径（单个文件时使用）')
    parser.add_argument('-d', '--output-dir', type=str, default='./encrypted',
                        help='输出目录（批量处理时使用，默认: ./encrypted）')
    parser.add_argument('-p', '--user-password', type=str, default='',
                        help='用户密码（打开PDF时需要）')
    parser.add_argument('-P', '--owner-password', type=str, default='',
                        help='拥有者密码（可修改权限）')
    parser.add_argument('-e', '--encryption', type=str, choices=['AES-128', 'AES-256'],
                        default='AES-256', help='加密级别（默认: AES-256）')
    
    parser.add_argument('--allow-print', action='store_true', default=False,
                        help='允许打印')
    parser.add_argument('--no-allow-print', action='store_false', dest='allow_print',
                        help='禁止打印（默认）')
    parser.add_argument('--allow-copy', action='store_true', default=False,
                        help='允许复制文本和图像')
    parser.add_argument('--no-allow-copy', action='store_false', dest='allow_copy',
                        help='禁止复制（默认）')
    parser.add_argument('--allow-modify', action='store_true', default=False,
                        help='允许修改文档内容')
    parser.add_argument('--no-allow-modify', action='store_false', dest='allow_modify',
                        help='禁止修改（默认）')
    parser.add_argument('--allow-annotations', action='store_true', default=False,
                        help='允许添加或修改注释')
    parser.add_argument('--allow-forms', action='store_true', default=False,
                        help='允许填写表单')
    parser.add_argument('--no-accessibility', action='store_true', default=False,
                        help='禁止辅助功能访问')
    
    args = parser.parse_args()
    
    input_files = []
    for pattern in args.input:
        if '*' in pattern or '?' in pattern:
            import glob
            matched = glob.glob(pattern)
            input_files.extend(matched)
        else:
            path = Path(pattern)
            if path.is_file():
                input_files.append(str(path))
            elif path.is_dir():
                pdf_files = list(path.glob('*.pdf'))
                input_files.extend([str(f) for f in pdf_files])
    
    if not input_files:
        print("错误: 未找到任何PDF文件")
        sys.exit(1)
    
    permissions = create_permissions(
        allow_print=args.allow_print,
        allow_copy=args.allow_copy,
        allow_modify=args.allow_modify,
        allow_annotations=args.allow_annotations,
        allow_form_filling=args.allow_forms,
        allow_accessibility=not args.no_accessibility
    )
    
    if len(input_files) == 1 and args.output:
        result = encrypt_pdf(
            input_path=input_files[0],
            output_path=args.output,
            user_password=args.user_password,
            owner_password=args.owner_password,
            permissions=permissions,
            encryption_level=args.encryption
        )
        if not result:
            sys.exit(1)
    else:
        results = batch_encrypt(
            input_files=input_files,
            output_dir=args.output_dir,
            user_password=args.user_password,
            owner_password=args.owner_password,
            permissions=permissions,
            encryption_level=args.encryption
        )
        
        print(f"\n{'='*50}")
        print(f"处理完成!")
        print(f"  总计: {results['total']} 个文件")
        print(f"  成功: {results['success']} 个")
        print(f"  失败: {results['failed']} 个")
        
        if results['failed_files']:
            print(f"\n失败的文件:")
            for f in results['failed_files']:
                print(f"  - {f}")
        
        if results['failed'] > 0:
            sys.exit(1)


if __name__ == '__main__':
    main()
