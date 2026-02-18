import pandas
import re
import pandas as pd
from lxml import etree
import requests

# ==========================================
# 初始化配置部分
# ==========================================

# 【知识点讲解】requests.Session()
# Session是requests库中的会话对象，用于保持TCP连接复用
# 传统方式：每次请求都建立新连接 → 3次握手 → 传输数据 → 4次挥手 → 效率低
# Session方式：建立一次连接后，后续请求复用同一连接 → 大幅提升效率
# 类似浏览器的"保持登录状态"功能，还可以保持cookies等会话信息
session = requests.Session()

# 【知识点讲解】列表（List）
# List是Python中最常用的数据结构之一，用于存储多个元素
# 特点：有序、可变、可包含不同类型元素
# 这里用all列表存储多个DataFrame，最后统一合并
# 类似一个文件夹，里面放了多个Excel表格，最后合并成一个大表格
all = []

# 【知识点讲解】input()函数
# input()用于从控制台获取用户输入，返回字符串类型
# int()将字符串转换为整数类型
# 期号格式说明：年份后两位+3位期数
# 例如：26001 = 2026年第1期，25196 = 2025年第196期
start = int(input('请输入起始期号'))
end = int(input('请输入结束期号'))

# 【知识点讲解】请求头（Request Headers）
# HTTP请求头包含客户端信息，服务器根据这些信息返回响应
# User-Agent：告诉服务器"我是谁"，模拟浏览器访问
# 如果不加请求头，很多网站会识别为爬虫并拒绝访问
# 可以在浏览器按F12 → Network → 点击任意请求 → Headers查看完整请求头
headres = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36 Edg/144.0.0.0'
}

# ==========================================
# 主循环：遍历每一期
# ==========================================

# 【知识点讲解】while循环
# while 条件: 当条件为True时，重复执行循环体
# 这里从start期号循环到end期号
# start <= end：只要起始期号不超过结束期号，就继续循环
while start <= end:
    i = 1  # 场次计数器，从第1场到第14场（传统足球每期14场比赛）
    
    # 【知识点讲解】f-string（格式化字符串）
    # Python3.6+引入的字符串格式化方式，简洁直观
    # 语法：f"字符串{变量}"
    # 等价于："字符串%s" % 变量 或 "字符串{}".format(变量)
    # expect是URL参数，指定期号
    url = f'https://trade.500.com/sfc/?expect={start}'
    
    # 【知识点讲解】HTTP GET请求
    # GET是HTTP最常用的请求方法，用于从服务器获取数据
    # session.get()发送GET请求，返回Response对象
    # .text属性获取响应的HTML文本内容
    # 状态码：200成功，404未找到，500服务器错误
    a = session.get(url).text
    
    # 【知识点讲解】HTML解析与XPath
    # etree.HTML()将HTML字符串解析为ElementTree对象（树形结构）
    # HTML由标签组成：<html> <body> <div> <a> 等
    # 解析后可以用XPath定位任意元素，类似在文件目录中找文件
    c = etree.HTML(a)
    
    # 打印当前处理的期号
    print(f'正在获取第{start-1}期')
    
    # 【知识点讲解】XPath语法
    # XPath是XML路径语言，用于在XML/HTML文档中查找信息
    # 常用语法：
    #   //  从任意位置选择节点
    #   tr  选择所有<tr>标签
    #   []  条件筛选
    #   @   选择属性
    #   contains(@class, "xxx")  class属性包含xxx
    # 这里选择同时包含bet-tb-tr和bet-tb-end两个class的<tr>标签
    rows = c.xpath('//tr[contains(@class,"bet-tb-tr") and contains(@class,"bet-tb-end")]')
    
    # ==========================================
    # 无数据时的处理逻辑
    # ==========================================
    
    # 【知识点讲解】空列表判断
    # if not rows: 判断列表是否为空
    # 在Python中，空列表、空字符串、0、None等都被视为False
    # 等价于：if len(rows) == 0:
    if not rows:
        # 【知识点讲解】字符串切片
        # str[start:end] 从start位置截取到end-1位置
        # str[:2] 从开头截取前2个字符
        # 例如："26001"[:2] → "26"
        # 注意：Python索引从0开始！
        if str(start)[:2] == '26':
            print(f'最新期为{start-1}期')
            break  # 【知识点讲解】break语句：立即终止整个循环
        else:
            # 【知识点讲解】整数除法与字符串拼接
            # // 是整数除法（向下取整），例如：25196 // 1000 = 25
            # +1 后得到年份+1：25 + 1 = 26
            # str() 将整数转为字符串
            # + 字符串拼接："26" + "001" = "26001"
            # int() 再转回整数
            start = int(str(start // 1000 + 1) + '001')
            continue  # 【知识点讲解】continue语句：跳过本次循环剩余部分，直接进入下一次循环
    
    # ==========================================
    # 内层循环：处理当期14场比赛
    # ==========================================
    
    while i <= 14:
        # 【知识点讲解】XPath属性选择
        # [@data-cid="{i}"] 选择data-cid属性值等于i的<tr>标签
        # //a[@class='team-l'] 选择该<tr>下class为team-l的<a>标签
        # /text() 获取标签的文本内容（即标签之间的文字）
        left = c.xpath(f'''//tr[@data-cid="{i}"]//a[@class='team-l']/text()''')
        
        # 客队名称
        right = c.xpath(f'''//tr[@data-cid="{i}"]//a[@class='team-r']/text()''')
        
        # 比分
        vs = c.xpath(f'''//tr[@data-cid="{i}"]//a[@class='red']/text()''')
        
        # 【知识点讲解】XPath获取属性值
        # //@data-bjpl 获取所有data-bjpl属性的值
        # @符号表示属性
        sg = c.xpath(f'''//tr[@data-cid="{i}"]//@data-bjpl''')
        
        # ==========================================
        # 比分和赛果处理
        # ==========================================
        
        if not vs:
            vs = ['None']
            s = ['None']
        else:
            # 【知识点讲解】split()方法
            # str.split(sep) 按分隔符sep分割字符串，返回列表
            # 例如："1:1".split(':') → ['1', '1']
            # 常用分隔符：空格、逗号、冒号、制表符\t等
            vv = vs[0].split(':')
            
            # 【知识点讲解】条件判断与类型转换
            # int() 将字符串转为整数，才能比较大小
            # 赛果编码：3=主胜，1=平，0=客胜（传统足彩标准）
            # 注意：这里用了3个独立的if，而不是if-elif-else
            # 因为比分只能是三种情况之一，不会同时满足多个条件
            if int(vv[0]) > int(vv[1]):
                s = 3
            elif int(vv[0]) == int(vv[1]):
                s = 1
            else:
                s = 0
        
        # ==========================================
        # 数据整理
        # ==========================================
        
        # 【知识点讲解】格式化字符串补零
        # i:02d 表示将整数i格式化为2位数字，不足2位前面补0
        # 例如：i=1 → "01"，i=10 → "10"
        # 常用格式：
        #   :d   整数
        #   :f   浮点数
        #   :.2f 保留2位小数的浮点数
        t = [f'{start}{i:02d}']
        
        # 【知识点讲解】列表推导式（List Comprehension）
        # Python最优雅的特性之一，用于快速生成列表
        # 语法：[表达式 for 变量 in 可迭代对象]
        # 等价于：
        #   sg_win = []
        #   for x in sg:
        #       sg_win.append(x.split(',')[0])
        # x.split(',')[0] 按逗号分割后取第1个元素（索引0）
        sg_win = [x.split(',')[0] for x in sg]   # 胜赔
        sg_draw = [x.split(',')[1] for x in sg]  # 平赔
        sg_lose = [x.split(',')[2] for x in sg]  # 负赔
        
        # 一等奖奖金
        jone = c.xpath('''//div[@class="zcfilter-l"]//span[@class="m-r20"][2]//span[@class="red"][2]/text()''')
        
        # 二等奖奖金
        jtwo = c.xpath('''//div[@class="zcfilter-l"]//span[@class="m-r20"][3]//span[@class="red"][2]/text()''')
        
        # ==========================================
        # 创建DataFrame并保存
        # ==========================================
        
        # 【知识点讲解】Pandas DataFrame
        # DataFrame是Pandas的核心数据结构，类似Excel表格
        # 由行（索引）和列组成，每列可以是不同类型
        # 创建方式：pd.DataFrame(字典)
        # 字典的key是列名，value是列数据（列表或数组）
        df = pd.DataFrame({
            '期号': t,
            '主队': left,
            '客队': right,
            '比分': vs,
            '赛果': s,
            '胜赔': sg_win,
            '平赔': sg_draw,
            '输赔': sg_lose,
            # 【知识点讲解】列表乘法
            # 列表 * 整数 表示重复列表多次
            # 例如：[1, 2] * 3 → [1, 2, 1, 2, 1, 2]
            # 这里jone和jtwo是列表，len(left)=1，所以乘以1等于原列表
            # 目的：确保所有列的长度一致（都是1行）
            '一等奖奖金': jone,
            '二等奖奖金': jtwo
        })
        
        # 【知识点讲解】列表append()方法
        # list.append(element) 在列表末尾添加一个元素
        # 注意：append()是原地修改，不返回新列表
        # 这里将每场比赛的DataFrame添加到all列表中
        all.append(df)
        
        i += 1  # 【知识点讲解】自增运算符
        # i += 1 等价于 i = i + 1
        # 类似还有：i -= 1, i *= 2, i /= 2 等
    
    start += 1

# ==========================================
# 数据合并与导出
# ==========================================

# 【知识点讲解】pd.concat()数据合并
# concat是concatenate的缩写，意为"连接"
# 功能：将多个DataFrame按行或列拼接
# 参数：
#   ignore_index=True  重新生成索引（0, 1, 2, ...），避免索引重复
#   axis=0             按行拼接（默认），axis=1按列拼接
# 类似：将多个Excel表格纵向拼接成一个大表格
final = pd.concat(all, ignore_index=True)

# 【知识点讲解】to_excel()导出Excel
# DataFrame.to_excel() 将数据保存为Excel文件
# 参数：
#   index=False  不保存行索引（Excel最左边的1, 2, 3...）
#   sheet_name   工作表名称，默认'Sheet1'
# 需要安装openpyxl库：pip install openpyxl
final.to_excel(f'传统足球.xlsx', index=False)
