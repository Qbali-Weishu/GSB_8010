#!/usr/bin/env python3
"""
创建测试PDF文件 - 模拟合同文档
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path


def create_contract_1(output_path: str):
    """创建测试合同1 - 服务协议"""
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.HexColor('#1a1a2e')
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=20,
        spaceAfter=10,
        textColor=colors.HexColor('#16213e')
    )
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        spaceAfter=12,
        leading=18
    )
    
    story = []
    
    story.append(Paragraph('服务协议', title_style))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('合同编号: SER-2026-001', styles['Normal']))
    story.append(Paragraph('签订日期: 2026年4月29日', styles['Normal']))
    story.append(Spacer(1, 30))
    
    story.append(Paragraph('第一条 双方当事人', heading_style))
    story.append(Paragraph('甲方：ABC科技有限公司（以下简称"甲方"）', body_style))
    story.append(Paragraph('地址：北京市朝阳区科技园A座1001室', body_style))
    story.append(Paragraph('法定代表人：张三', body_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph('乙方：XYZ咨询服务有限公司（以下简称"乙方"）', body_style))
    story.append(Paragraph('地址：上海市浦东新区金融中心B座2005室', body_style))
    story.append(Paragraph('法定代表人：李四', body_style))
    
    story.append(Paragraph('第二条 服务内容', heading_style))
    story.append(Paragraph('2.1 乙方同意按照本协议的约定，向甲方提供以下专业咨询服务：', body_style))
    story.append(Paragraph('（1）企业数字化转型战略规划咨询；', body_style))
    story.append(Paragraph('（2）信息系统架构设计与优化；', body_style))
    story.append(Paragraph('（3）项目实施过程中的技术指导；', body_style))
    story.append(Paragraph('（4）团队培训与知识转移。', body_style))
    
    story.append(Paragraph('第三条 服务期限', heading_style))
    story.append(Paragraph('3.1 本协议的服务期限自2026年5月1日起至2027年4月30日止，共计12个月。', body_style))
    story.append(Paragraph('3.2 服务期满前30日，如双方均未书面提出终止协议，则本协议自动延续12个月。', body_style))
    
    story.append(Paragraph('第四条 服务费用', heading_style))
    story.append(Paragraph('4.1 本协议项下的服务费用总额为人民币1,200,000元整（大写：人民币壹佰贰拾万元整）。', body_style))
    story.append(Paragraph('4.2 付款方式：甲方分四期支付服务费用，每季度支付人民币300,000元。', body_style))
    
    story.append(Paragraph('第五条 保密条款', heading_style))
    story.append(Paragraph('5.1 双方应对在本协议履行过程中知悉的对方商业秘密、技术信息和客户信息等予以严格保密。', body_style))
    story.append(Paragraph('5.2 未经对方书面同意，任何一方不得向第三方披露、转让或许可使用上述保密信息。', body_style))
    story.append(Paragraph('5.3 本保密条款在本协议终止后三年内仍然有效。', body_style))
    
    story.append(Paragraph('第六条 违约责任', heading_style))
    story.append(Paragraph('6.1 如甲方未按约定支付服务费用，每逾期一日，应按逾期金额的万分之五向乙方支付违约金。', body_style))
    story.append(Paragraph('6.2 如乙方未按约定提供服务，甲方有权要求乙方采取补救措施，并有权相应减少服务费用。', body_style))
    
    story.append(Spacer(1, 50))
    
    table_data = [
        ['甲方（盖章）', '乙方（盖章）'],
        ['', ''],
        ['法定代表人或授权代表：', '法定代表人或授权代表：'],
        ['日期：____年____月____日', '日期：____年____月____日']
    ]
    
    table = Table(table_data, colWidths=[3*inch, 3*inch])
    table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
    ]))
    story.append(table)
    
    doc.build(story)
    print(f"✅ 创建测试PDF: {output_path}")


def create_contract_2(output_path: str):
    """创建测试合同2 - 销售合同"""
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=22,
        spaceAfter=30,
        textColor=colors.HexColor('#0f3460')
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=20,
        spaceAfter=10,
        textColor=colors.HexColor('#16213e')
    )
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        spaceAfter=12,
        leading=18
    )
    
    story = []
    
    story.append(Paragraph('产品销售合同', title_style))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('合同编号: SAL-2026-045', styles['Normal']))
    story.append(Paragraph('签订地点：广州市天河区', styles['Normal']))
    story.append(Paragraph('签订日期：2026年4月29日', styles['Normal']))
    story.append(Spacer(1, 30))
    
    story.append(Paragraph('第一条 产品信息', heading_style))
    
    product_table_data = [
        ['序号', '产品名称', '规格型号', '数量', '单价（元）', '小计（元）'],
        ['1', '企业管理系统', 'V5.0-Enterprise', '1', '500,000', '500,000'],
        ['2', '数据库服务器', 'Dell PowerEdge R750', '2', '85,000', '170,000'],
        ['3', '实施服务', '专业实施', '100人天', '2,000', '200,000'],
        ['4', '年度维护服务', '7x24小时支持', '1年', '30,000', '30,000'],
        ['', '', '', '', '合计：', '900,000']
    ]
    
    product_table = Table(product_table_data, colWidths=[0.5*inch, 1.5*inch, 1.2*inch, 0.8*inch, 1.2*inch, 1.2*inch])
    product_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -2), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e8f4f8')),
        ('BOLD', (0, 0), (-1, 0), True),
        ('SPAN', (0, -1), (3, -1)),
        ('ALIGN', (4, -1), (-1, -1), 'RIGHT'),
        ('BOLD', (4, -1), (-1, -1), True),
    ]))
    story.append(product_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('第二条 付款方式', heading_style))
    story.append(Paragraph('2.1 合同签订后3个工作日内，甲方支付合同总额的30%作为预付款，即人民币270,000元整。', body_style))
    story.append(Paragraph('2.2 产品到货并验收合格后3个工作日内，甲方支付合同总额的40%，即人民币360,000元整。', body_style))
    story.append(Paragraph('2.3 系统上线运行满1个月并验收合格后3个工作日内，甲方支付合同总额的25%，即人民币225,000元整。', body_style))
    story.append(Paragraph('2.4 剩余5%作为质量保证金，即人民币45,000元整，在系统验收合格满12个月后7个工作日内支付。', body_style))
    
    story.append(Paragraph('第三条 交货方式', heading_style))
    story.append(Paragraph('3.1 交货地点：甲方指定地点（深圳市南山区科技园）。', body_style))
    story.append(Paragraph('3.2 交货时间：乙方应在收到预付款后20个工作日内完成产品交付。', body_style))
    story.append(Paragraph('3.3 运输方式及费用：由乙方负责安排运输并承担相关费用。', body_style))
    
    story.append(Paragraph('第四条 质量保证', heading_style))
    story.append(Paragraph('4.1 乙方保证所提供的产品是全新的、未使用过的，且完全符合合同规定的质量、规格和性能要求。', body_style))
    story.append(Paragraph('4.2 产品质保期为验收合格之日起12个月。质保期内如发现产品质量问题，乙方负责免费维修或更换。', body_style))
    story.append(Paragraph('4.3 软件系统提供终身技术支持，质保期后可续签维护服务协议。', body_style))
    
    story.append(Paragraph('第五条 知识产权', heading_style))
    story.append(Paragraph('5.1 乙方保证对所提供的软件产品拥有合法的知识产权或授权使用权。', body_style))
    story.append(Paragraph('5.2 甲方在支付全部合同款项后，获得软件产品的非独占、不可转让的使用权。', body_style))
    story.append(Paragraph('5.3 未经乙方书面同意，甲方不得对软件进行反向工程、反编译或反汇编。', body_style))
    
    story.append(Spacer(1, 40))
    
    sign_table_data = [
        ['甲方：（盖章）', '乙方：（盖章）'],
        ['单位名称：甲方公司', '单位名称：乙方公司'],
        ['法定代表人：', '法定代表人：'],
        ['委托代理人：', '委托代理人：'],
        ['日期：2026年4月29日', '日期：2026年4月29日']
    ]
    
    sign_table = Table(sign_table_data, colWidths=[3*inch, 3*inch])
    sign_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(sign_table)
    
    doc.build(story)
    print(f"✅ 创建测试PDF: {output_path}")


def create_contract_3(output_path: str):
    """创建测试合同3 - 保密协议"""
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=20,
        spaceAfter=30,
        textColor=colors.HexColor('#2d4263')
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=13,
        spaceBefore=18,
        spaceAfter=8,
        textColor=colors.HexColor('#1a1a2e')
    )
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        spaceAfter=12,
        leading=18
    )
    
    story = []
    
    story.append(Paragraph('保密协议', title_style))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph('协议编号: NDA-2026-078', styles['Normal']))
    story.append(Paragraph('签订日期：2026年4月29日', styles['Normal']))
    story.append(Spacer(1, 30))
    
    story.append(Paragraph('鉴于', heading_style))
    story.append(Paragraph('甲方和乙方拟就潜在的业务合作事宜进行讨论，双方在讨论过程中可能需要向对方披露某些保密信息。为保护双方的合法权益，经友好协商，达成如下保密协议：', body_style))
    
    story.append(Paragraph('第一条 定义', heading_style))
    story.append(Paragraph('1.1 "保密信息"指披露方以书面、口头、电子或其他任何形式向接收方披露的所有信息，包括但不限于：', body_style))
    story.append(Paragraph('（1）技术信息：产品设计、技术方案、源代码、算法、测试报告等；', body_style))
    story.append(Paragraph('（2）商业信息：客户名单、价格策略、销售数据、财务信息等；', body_style))
    story.append(Paragraph('（3）其他被明确标注为保密的信息。', body_style))
    story.append(Paragraph('1.2 "接收方"指接收保密信息的一方；"披露方"指向对方提供保密信息的一方。', body_style))
    
    story.append(Paragraph('第二条 保密义务', heading_style))
    story.append(Paragraph('2.1 接收方应对披露方的保密信息予以严格保密，不得向任何第三方披露。', body_style))
    story.append(Paragraph('2.2 接收方仅可向因工作需要必须知晓保密信息的员工、顾问或代理人披露，且应确保该等人员承担不低于本协议要求的保密义务。', body_style))
    story.append(Paragraph('2.3 接收方应采取不低于保护其自身同等重要保密信息的措施来保护披露方的保密信息。', body_style))
    
    story.append(Paragraph('第三条 保密期限', heading_style))
    story.append(Paragraph('3.1 本协议项下的保密义务自保密信息披露之日起，持续5年有效。', body_style))
    story.append(Paragraph('3.2 对于商业秘密信息，保密义务持续至该信息不再构成商业秘密为止。', body_style))
    
    story.append(Paragraph('第四条 免责条款', heading_style))
    story.append(Paragraph('4.1 如接收方能证明以下情形之一，则该信息不适用本协议的保密义务：', body_style))
    story.append(Paragraph('（1）在披露方披露之前，接收方已合法拥有该信息；', body_style))
    story.append(Paragraph('（2）该信息已公开或可从公开渠道获得；', body_style))
    story.append(Paragraph('（3）接收方在未使用披露方保密信息的情况下独立开发获得；', body_style))
    story.append(Paragraph('（4）经披露方事先书面同意披露；', body_style))
    story.append(Paragraph('（5）根据法律、法规要求或有权机关命令必须披露，但接收方应在可能的情况下提前书面通知披露方。', body_style))
    
    story.append(Paragraph('第五条 违约责任', heading_style))
    story.append(Paragraph('5.1 如接收方违反本协议的保密义务，应向披露方支付违约金，违约金金额为人民币500,000元。', body_style))
    story.append(Paragraph('5.2 如违约金不足以弥补披露方因此遭受的全部损失，接收方还应赔偿差额部分。', body_style))
    
    story.append(Paragraph('第六条 其他', heading_style))
    story.append(Paragraph('6.1 本协议的订立、效力、解释、履行及争议的解决均适用中华人民共和国法律。', body_style))
    story.append(Paragraph('6.2 因本协议引起的或与本协议有关的任何争议，双方应通过友好协商解决；协商不成的，任何一方可向有管辖权的人民法院提起诉讼。', body_style))
    story.append(Paragraph('6.3 本协议自双方签字盖章之日起生效，有效期为5年。', body_style))
    
    story.append(Spacer(1, 50))
    
    sign_table = Table([
        ['甲方：（盖章）', '乙方：（盖章）'],
        ['', ''],
        ['签字：_______________', '签字：_______________'],
        ['日期：2026年4月29日', '日期：2026年4月29日']
    ], colWidths=[3*inch, 3*inch])
    sign_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
    ]))
    story.append(sign_table)
    
    doc.build(story)
    print(f"✅ 创建测试PDF: {output_path}")


def main():
    test_dir = Path('./test_pdfs')
    test_dir.mkdir(parents=True, exist_ok=True)
    
    create_contract_1(str(test_dir / '服务协议_SER-2026-001.pdf'))
    create_contract_2(str(test_dir / '产品销售合同_SAL-2026-045.pdf'))
    create_contract_3(str(test_dir / '保密协议_NDA-2026-078.pdf'))
    
    print(f"\n{'='*50}")
    print(f"测试PDF文件创建完成！")
    print(f"文件位置: {test_dir.absolute()}")
    print(f"{'='*50}")


if __name__ == '__main__':
    main()
