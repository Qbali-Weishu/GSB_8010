#!/usr/bin/env python3
"""
PDF权限控制器 - 批量加密PDF并设置权限
支持AES-128和AES-256加密，可设置打印、复制、修改等权限

版本: 2.0
改进内容:
- 用户密码验证（自动生成或报错）
- 重名检测和覆盖控制
- 简化参数（只用肯定式，默认禁止）
- 支持递归扫描子目录
- 错误处理模式（跳过/终止）
- 日志记录功能
"""

import argparse
import glob
import logging
import random
import string
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, Tuple

import pikepdf
from pikepdf import Encryption, Permissions


def generate_password(length: int = 12) -> str:
    """
    生成随机密码
    
    Args:
        length: 密码长度
    
    Returns:
        随机密码字符串
    """
    uppercase = string.ascii_uppercase
    lowercase = string.ascii_lowercase
    digits = string.digits
    special_chars = '!@#$%^&*'
    
    password_chars = [
        random.choice(uppercase),
        random.choice(lowercase),
        random.choice(digits),
        random.choice(special_chars)
    ]
    
    all_chars = uppercase + lowercase + digits + special_chars
    for _ in range(length - 4):
        password_chars.append(random.choice(all_chars))
    
    random.shuffle(password_chars)
    return ''.join(password_chars)


def setup_logging(log_file: Optional[str] = None) -> logging.Logger:
    """
    设置日志记录
    
    Args:
        log_file: 日志文件路径
    
    Returns:
        Logger实例
    """
    logger = logging.getLogger('pdf_encryptor')
    logger.setLevel(logging.DEBUG)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter('%(message)s')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger


def create_permissions(
    allow_print: bool = False,
    allow_copy: bool = False,
    allow_modify: bool = False,
    allow_annotations: bool = False,
    allow_form_filling: bool = False,
    allow_accessibility: bool = False
) -> Permissions:
    """
    创建权限设置对象（默认全部禁止）
    
    Args:
        allow_print: 允许打印（包括低质量和高质量）
        allow_copy: 允许复制文本和图像（内容提取）
        allow_modify: 允许修改文档内容
        allow_annotations: 允许添加或修改注释
        allow_form_filling: 允许填写表单
        allow_accessibility: 允许辅助功能访问（屏幕阅读器等）
    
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


def get_output_path(
    input_path: Path,
    output_dir: Path,
    preserve_structure: bool = False,
    base_dir: Optional[Path] = None
) -> Path:
    """
    计算输出文件路径
    
    Args:
        input_path: 输入文件路径
        output_dir: 输出根目录
        preserve_structure: 是否保留目录结构
        base_dir: 基础目录（用于计算相对路径）
    
    Returns:
        输出文件路径
    """
    if preserve_structure and base_dir:
        try:
            relative = input_path.relative_to(base_dir)
            output_path = output_dir / relative
        except ValueError:
            output_path = output_dir / input_path.name
    else:
        output_path = output_dir / input_path.name
    
    return output_path


def check_overwrite(
    output_path: Path,
    overwrite_mode: str,
    logger: logging.Logger
) -> Tuple[bool, Optional[Path]]:
    """
    检查并处理文件覆盖
    
    Args:
        output_path: 目标输出路径
        overwrite_mode: 覆盖模式 ('ask', 'overwrite', 'skip', 'rename')
        logger: 日志记录器
    
    Returns:
        (是否继续处理, 实际输出路径)
    """
    if not output_path.exists():
        return True, output_path
    
    if overwrite_mode == 'skip':
        logger.info(f"⏭️  跳过（文件已存在）: {output_path}")
        return False, None
    
    if overwrite_mode == 'overwrite':
        logger.info(f"🔄 覆盖已存在文件: {output_path}")
        return True, output_path
    
    if overwrite_mode == 'rename':
        counter = 1
        while output_path.exists():
            name = output_path.stem
            ext = output_path.suffix
            new_name = f"{name}_{counter:03d}{ext}"
            output_path = output_path.parent / new_name
            counter += 1
        logger.info(f"🔄 重命名为: {output_path}")
        return True, output_path
    
    if overwrite_mode == 'ask':
        while True:
            response = input(f"\n文件已存在: {output_path}\n请选择操作 [o]覆盖/[s]跳过/[r]重命名/[a]全部覆盖/[q]退出: ").strip().lower()
            if response == 'o':
                return True, output_path
            elif response == 's':
                return False, None
            elif response == 'r':
                new_name = input("请输入新文件名（不含路径）: ").strip()
                if not new_name:
                    logger.warning("文件名不能为空，请重试")
                    continue
                if not new_name.lower().endswith('.pdf'):
                    new_name += '.pdf'
                new_path = output_path.parent / new_name
                if new_path.exists():
                    logger.warning(f"文件名 {new_name} 也已存在，请重试")
                    continue
                return True, new_path
            elif response == 'a':
                return True, output_path
            elif response == 'q':
                logger.info("用户取消操作")
                sys.exit(0)
            else:
                logger.warning("无效输入，请重试")
    
    return True, output_path


def encrypt_single_pdf(
    input_path: Path,
    output_path: Path,
    user_password: str,
    owner_password: str,
    permissions: Permissions,
    encryption_level: str,
    logger: logging.Logger
) -> Tuple[bool, Optional[str]]:
    """
    加密单个PDF文件（带详细错误信息）
    
    Args:
        input_path: 输入PDF文件路径
        output_path: 输出PDF文件路径
        user_password: 用户密码
        owner_password: 拥有者密码
        permissions: 权限设置
        encryption_level: 加密级别
        logger: 日志记录器
    
    Returns:
        (是否成功, 错误信息)
    """
    try:
        if not input_path.exists():
            return False, f"输入文件不存在"
        
        if input_path.suffix.lower() != '.pdf':
            return False, f"不是有效的PDF文件"
        
        try:
            with open(input_path, 'rb') as f:
                header = f.read(5)
                if header != b'%PDF-':
                    return False, f"文件格式不正确（缺少PDF头部标识）"
        except IOError as e:
            return False, f"无法读取文件: {str(e)}"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with pikepdf.open(input_path) as pdf:
                R_value = 6 if encryption_level == "AES-256" else 4
                
                encryption = Encryption(
                    user=user_password,
                    owner=owner_password,
                    allow=permissions,
                    R=R_value
                )
                
                pdf.save(output_path, encryption=encryption)
        except pikepdf.PasswordError:
            return False, f"源PDF已加密，无法处理（需要提供正确密码解密）"
        except pikepdf.PdfError as e:
            return False, f"PDF处理错误: {str(e)}"
        except Exception as e:
            return False, f"加密过程出错: {str(e)}"
        
        return True, None
        
    except Exception as e:
        return False, f"未知错误: {str(e)}"


def find_pdf_files(
    paths: list,
    recursive: bool = False,
    logger: Optional[logging.Logger] = None
) -> list:
    """
    查找所有PDF文件
    
    Args:
        paths: 输入路径列表（文件、目录、通配符）
        recursive: 是否递归扫描子目录
        logger: 日志记录器
    
    Returns:
        找到的PDF文件路径列表
    """
    pdf_files = []
    base_dirs = []
    
    for pattern in paths:
        if '*' in pattern or '?' in pattern:
            matched = glob.glob(pattern, recursive=recursive)
            for m in matched:
                p = Path(m)
                if p.is_file() and p.suffix.lower() == '.pdf':
                    pdf_files.append(p)
                    parent = p.parent
                    if parent not in base_dirs:
                        base_dirs.append(parent)
        else:
            path = Path(pattern)
            if path.is_file():
                if path.suffix.lower() == '.pdf':
                    pdf_files.append(path)
                    parent = path.parent
                    if parent not in base_dirs:
                        base_dirs.append(parent)
            elif path.is_dir():
                if recursive:
                    found = list(path.rglob('*.pdf'))
                else:
                    found = list(path.glob('*.pdf'))
                pdf_files.extend(found)
                if path not in base_dirs:
                    base_dirs.append(path)
    
    pdf_files = sorted(set(pdf_files), key=str)
    
    if logger:
        logger.debug(f"扫描路径: {paths}")
        logger.debug(f"递归模式: {recursive}")
        logger.debug(f"找到 {len(pdf_files)} 个PDF文件")
        for i, f in enumerate(pdf_files, 1):
            logger.debug(f"  {i}. {f}")
    
    return pdf_files, base_dirs


def log_operation_summary(
    logger: logging.Logger,
    start_time: float,
    results: Dict[str, Any],
    user_password: str,
    owner_password: str,
    permissions: Permissions,
    encryption_level: str
):
    """
    记录操作摘要到日志
    
    Args:
        logger: 日志记录器
        start_time: 开始时间
        results: 处理结果
        user_password: 用户密码
        owner_password: 拥有者密码
        permissions: 权限设置
        encryption_level: 加密级别
    """
    elapsed = time.time() - start_time
    
    logger.info(f"\n{'='*70}")
    logger.info("处理完成摘要")
    logger.info(f"{'='*70}")
    logger.info(f"开始时间: {datetime.fromtimestamp(start_time).strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"耗时: {elapsed:.2f} 秒")
    logger.info(f"")
    logger.info(f"加密参数:")
    logger.info(f"  加密级别: {encryption_level}")
    logger.info(f"  用户密码: {'*' * len(user_password)} ({len(user_password)} 字符)")
    logger.info(f"  拥有者密码: {'*' * len(owner_password)} ({len(owner_password)} 字符)")
    logger.info(f"")
    logger.info(f"权限设置 (✅=允许, ❌=禁止):")
    logger.info(f"  打印: {'✅' if permissions.print_highres else '❌'}")
    logger.info(f"  复制/内容提取: {'✅' if permissions.extract else '❌'}")
    logger.info(f"  修改文档: {'✅' if permissions.modify_other else '❌'}")
    logger.info(f"  注释: {'✅' if permissions.modify_annotation else '❌'}")
    logger.info(f"  表单填写: {'✅' if permissions.modify_form else '❌'}")
    logger.info(f"  辅助功能: {'✅' if permissions.accessibility else '❌'}")
    logger.info(f"")
    logger.info(f"处理统计:")
    logger.info(f"  总计: {results['total']} 个文件")
    logger.info(f"  成功: {results['success']} 个")
    logger.info(f"  跳过: {results['skipped']} 个")
    logger.info(f"  失败: {results['failed']} 个")
    
    if results['failed_files']:
        logger.info(f"")
        logger.info(f"失败的文件列表:")
        for filepath, error in results['failed_files']:
            logger.info(f"  - {filepath}")
            logger.info(f"    错误: {error}")
    
    logger.info(f"{'='*70}")


def main():
    parser = argparse.ArgumentParser(
        description='PDF权限控制器 v2.0 - 加密PDF并设置权限限制',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 基本加密（默认禁止所有权限）
  python pdf_permission_controller.py -i input.pdf -o output.pdf -p mypassword
  
  # 允许打印，但禁止复制和修改
  python pdf_permission_controller.py -i input.pdf -o output.pdf -p pass123 --allow-print
  
  # 批量加密目录（自动生成密码）
  python pdf_permission_controller.py -i ./docs -d ./encrypted --auto-password
  
  # 递归扫描子目录，保留目录结构
  python pdf_permission_controller.py -i ./docs -r -d ./encrypted --preserve-structure -p secret
  
  # 覆盖已存在文件，失败时跳过
  python pdf_permission_controller.py -i *.pdf -d ./out -p pass --overwrite --on-error skip
  
  # 启用日志记录
  python pdf_permission_controller.py -i *.pdf -d ./out -p pass --log encrypt.log
  
权限参数说明（默认全部禁止，使用 --allow-* 启用）:
  --allow-print        允许打印（高质量和低质量）
  --allow-copy         允许复制文本和图像（内容提取）
  --allow-modify       允许修改文档内容
  --allow-annotations  允许添加或修改注释
  --allow-forms        允许填写表单
  --allow-accessibility 允许辅助功能访问（屏幕阅读器）
        '''
    )
    
    parser.add_argument('-i', '--input', nargs='+', required=True,
                        help='输入PDF文件/目录路径（可多个，支持通配符）')
    parser.add_argument('-o', '--output', type=str,
                        help='输出PDF文件路径（单个文件时使用）')
    parser.add_argument('-d', '--output-dir', type=str, default='./encrypted',
                        help='输出目录（批量处理时使用，默认: ./encrypted）')
    parser.add_argument('-r', '--recursive', action='store_true', default=False,
                        help='递归扫描子目录中的PDF文件')
    parser.add_argument('--preserve-structure', action='store_true', default=False,
                        help='保留源文件的目录结构到输出目录')
    
    parser.add_argument('-p', '--user-password', type=str, default='',
                        help='用户密码（打开PDF时需要）')
    parser.add_argument('-P', '--owner-password', type=str, default='',
                        help='拥有者密码（管理权限，默认与用户密码相同）')
    parser.add_argument('--auto-password', action='store_true', default=False,
                        help='自动生成随机密码（不指定-p时使用）')
    parser.add_argument('--password-length', type=int, default=12,
                        help='自动生成密码的长度（默认12）')
    
    parser.add_argument('-e', '--encryption', type=str, choices=['AES-128', 'AES-256'],
                        default='AES-256', help='加密级别（默认: AES-256）')
    
    parser.add_argument('--allow-print', action='store_true', default=False,
                        help='允许打印（默认禁止）')
    parser.add_argument('--allow-copy', action='store_true', default=False,
                        help='允许复制文本和图像（默认禁止）')
    parser.add_argument('--allow-modify', action='store_true', default=False,
                        help='允许修改文档内容（默认禁止）')
    parser.add_argument('--allow-annotations', action='store_true', default=False,
                        help='允许添加或修改注释（默认禁止）')
    parser.add_argument('--allow-forms', action='store_true', default=False,
                        help='允许填写表单（默认禁止）')
    parser.add_argument('--allow-accessibility', action='store_true', default=False,
                        help='允许辅助功能访问（默认禁止）')
    
    parser.add_argument('--overwrite-mode', type=str, 
                        choices=['ask', 'overwrite', 'skip', 'rename'],
                        default='ask',
                        help='文件已存在时的处理方式: ask(询问)/overwrite(覆盖)/skip(跳过)/rename(重命名)（默认: ask）')
    parser.add_argument('--overwrite', action='store_true', default=False,
                        help='快捷方式: 覆盖已存在文件（等同于 --overwrite-mode overwrite）')
    parser.add_argument('--on-error', type=str, choices=['stop', 'skip'],
                        default='stop',
                        help='处理失败时的操作: stop(终止)/skip(跳过继续)（默认: stop）')
    
    parser.add_argument('--log', type=str, default=None,
                        help='日志文件路径（启用日志记录）')
    parser.add_argument('--verbose', '-v', action='count', default=0,
                        help='详细输出（可多次使用）')
    
    args = parser.parse_args()
    
    logger = setup_logging(args.log)
    
    if args.verbose >= 1:
        for handler in logger.handlers:
            if isinstance(handler, logging.StreamHandler):
                handler.setLevel(logging.DEBUG)
    
    start_time = time.time()
    
    logger.info(f"\n{'='*70}")
    logger.info("PDF权限控制器 v2.0")
    logger.info(f"{'='*70}")
    logger.info(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"")
    
    user_password = args.user_password
    owner_password = args.owner_password
    
    if not user_password:
        if args.auto_password:
            user_password = generate_password(args.password_length)
            logger.info(f"🔑 自动生成用户密码: {user_password}")
            if not owner_password:
                owner_password = generate_password(args.password_length)
                logger.info(f"🔑 自动生成拥有者密码: {owner_password}")
        else:
            logger.error("❌ 错误: 用户密码不能为空")
            logger.error("   请使用 -p 指定密码，或使用 --auto-password 自动生成")
            sys.exit(1)
    
    if not owner_password:
        owner_password = user_password
        logger.info(f"ℹ️  拥有者密码未指定，使用用户密码")
    
    overwrite_mode = 'overwrite' if args.overwrite else args.overwrite_mode
    
    logger.info(f"参数配置:")
    logger.info(f"  输入路径: {args.input}")
    logger.info(f"  输出目录: {args.output_dir}")
    logger.info(f"  递归扫描: {'是' if args.recursive else '否'}")
    logger.info(f"  保留目录结构: {'是' if args.preserve_structure else '否'}")
    logger.info(f"  加密级别: {args.encryption}")
    logger.info(f"  覆盖模式: {overwrite_mode}")
    logger.info(f"  错误处理: {'终止' if args.on_error == 'stop' else '跳过'}")
    logger.info(f"")
    
    permissions = create_permissions(
        allow_print=args.allow_print,
        allow_copy=args.allow_copy,
        allow_modify=args.allow_modify,
        allow_annotations=args.allow_annotations,
        allow_form_filling=args.allow_forms,
        allow_accessibility=args.allow_accessibility
    )
    
    logger.info(f"权限设置:")
    logger.info(f"  打印: {'✅ 允许' if permissions.print_highres else '❌ 禁止'}")
    logger.info(f"  复制: {'✅ 允许' if permissions.extract else '❌ 禁止'}")
    logger.info(f"  修改: {'✅ 允许' if permissions.modify_other else '❌ 禁止'}")
    logger.info(f"  注释: {'✅ 允许' if permissions.modify_annotation else '❌ 禁止'}")
    logger.info(f"  表单: {'✅ 允许' if permissions.modify_form else '❌ 禁止'}")
    logger.info(f"  辅助功能: {'✅ 允许' if permissions.accessibility else '❌ 禁止'}")
    logger.info(f"")
    
    logger.info("正在扫描PDF文件...")
    pdf_files, base_dirs = find_pdf_files(args.input, args.recursive, logger if args.verbose >= 1 else None)
    
    if not pdf_files:
        logger.error("❌ 错误: 未找到任何PDF文件")
        sys.exit(1)
    
    logger.info(f"✅ 找到 {len(pdf_files)} 个PDF文件")
    if args.verbose >= 1:
        for i, f in enumerate(pdf_files, 1):
            logger.info(f"  {i}. {f}")
    logger.info(f"")
    
    output_dir = Path(args.output_dir)
    
    if len(pdf_files) == 1 and args.output:
        single_output = Path(args.output)
        should_process, actual_output = check_overwrite(single_output, overwrite_mode, logger)
        
        if should_process and actual_output:
            logger.info(f"正在处理: {pdf_files[0]}")
            success, error = encrypt_single_pdf(
                input_path=pdf_files[0],
                output_path=actual_output,
                user_password=user_password,
                owner_password=owner_password,
                permissions=permissions,
                encryption_level=args.encryption,
                logger=logger
            )
            
            if success:
                logger.info(f"✅ 加密成功: {actual_output}")
            else:
                logger.error(f"❌ 加密失败: {pdf_files[0]}")
                logger.error(f"   错误: {error}")
                sys.exit(1)
        
        sys.exit(0)
    
    results = {
        'total': len(pdf_files),
        'success': 0,
        'skipped': 0,
        'failed': 0,
        'failed_files': []
    }
    
    base_dir = base_dirs[0] if len(base_dirs) == 1 and args.preserve_structure else None
    
    logger.info(f"开始批量处理...")
    logger.info(f"{'-'*70}")
    
    for idx, input_path in enumerate(pdf_files, 1):
        logger.info(f"")
        logger.info(f"[{idx}/{len(pdf_files)}] 处理: {input_path}")
        
        output_path = get_output_path(input_path, output_dir, args.preserve_structure, base_dir)
        
        should_process, actual_output = check_overwrite(output_path, overwrite_mode, logger)
        
        if not should_process:
            results['skipped'] += 1
            continue
        
        if actual_output:
            success, error = encrypt_single_pdf(
                input_path=input_path,
                output_path=actual_output,
                user_password=user_password,
                owner_password=owner_password,
                permissions=permissions,
                encryption_level=args.encryption,
                logger=logger
            )
            
            if success:
                logger.info(f"✅ 加密成功: {actual_output}")
                results['success'] += 1
            else:
                logger.error(f"❌ 加密失败: {input_path}")
                logger.error(f"   错误: {error}")
                results['failed'] += 1
                results['failed_files'].append((str(input_path), error))
                
                if args.on_error == 'stop':
                    logger.error(f"\n❌ 检测到错误，终止处理（使用 --on-error skip 可跳过错误继续）")
                    log_operation_summary(
                        logger, start_time, results,
                        user_password, owner_password, permissions, args.encryption
                    )
                    sys.exit(1)
    
    log_operation_summary(
        logger, start_time, results,
        user_password, owner_password, permissions, args.encryption
    )
    
    if results['failed'] > 0:
        sys.exit(1)
    
    sys.exit(0)


if __name__ == '__main__':
    main()
