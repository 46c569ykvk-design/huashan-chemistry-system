import os
from datetime import datetime

from config import Config
from models import CourseResource, ExperimentTask, KnowledgeCard, SystemSetting, User, db


RESOURCE_COLUMNS = {
    "source_url": "VARCHAR(500)",
    "source_name": "VARCHAR(160)",
    "resource_type": "VARCHAR(30) DEFAULT 'local'",
}


RESOURCE_FILES = {
    "huashan_chemistry_worksheet.md": """# 花山岩画化学课程学习单

一、情境导入：花山岩画为什么历经千年仍保持赭红色？

二、资料阅读：花山岩画红色颜料与赤铁矿、三氧化二铁有关。

三、核心问题：

1. 赤铁矿的主要成分是什么？

2. Fe2O3 为什么呈红棕色？

3. 矿物颜料比普通有机颜料更稳定的原因可能是什么？

4. 如何设计一个模拟实验比较不同颜料的耐酸性和耐水性？

四、实验记录：

实验材料：

实验步骤：

实验现象：

实验结论：

五、反思提升：从化学角度提出一条岩画保护建议。
""",
    "carbonate_acid_erosion_record.md": """# 碳酸盐岩石酸蚀模拟实验记录表

一、实验目的：

探究酸性环境对碳酸盐岩石样品的影响，理解岩体风化和文物保护之间的关系。

二、实验原理：

碳酸钙可与酸反应生成二氧化碳、水和可溶性钙盐。

三、实验材料：

碳酸钙样品、稀醋酸、蒸馏水、滴管、烧杯、电子天平。

四、实验步骤：

1. 称取等质量碳酸钙样品。

2. 分别加入蒸馏水和稀醋酸。

3. 观察气泡、质量变化和表面形貌变化。

4. 记录实验数据。

五、数据记录表：

样品编号 | 处理液体 | 反应现象 | 质量变化 | 结论

六、误差分析：

七、文物保护启示：
""",
    "course_resource_checklist.md": """# 花山岩画化学课程资源建设清单

一、文化资源：

花山岩画实景图、世界遗产介绍、骆越文化资料。

二、化学资源：

赤铁矿与氧化铁、碳酸盐岩体风化、酸雨腐蚀、无机保护材料、高分子保护材料。

三、教学资源：

教学课件、学习单、实验记录表、评价量表、学生作品模板。

四、拓展资源：

视频链接、二维码资源、优秀作品展示、课程成果报告。
""",
}


RESOURCE_SEEDS = [
    {
        "title": "左江花山岩画文化景观世界遗产基础资料",
        "category": "阅读资料",
        "keywords": "花山岩画, 世界文化遗产, 骆越文化, 喀斯特地貌",
        "grade_level": "高中",
        "chapter": "地方文化与化学真实情境",
        "description": "UNESCO 世界遗产中心关于左江花山岩画文化景观的基础介绍，可用于课程导入、文化背景介绍和真实情境创设。",
        "resource_type": "external",
        "source_name": "UNESCO 世界遗产中心",
        "source_url": "https://whc.unesco.org/zh/list/1508",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画实景图文资料",
        "category": "花山岩画图片",
        "keywords": "花山岩画, 实景图, 崇左宁明, 赭红岩画",
        "grade_level": "高中",
        "chapter": "课程导入与情境创设",
        "description": "新华网关于花山岩画的图文报道，可作为课程资源中的实景图片来源和背景阅读材料。",
        "resource_type": "external",
        "source_name": "新华网",
        "source_url": "https://www.news.cn/photo/2023-08/09/c_1129794963.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画颜料成分与赤铁矿资料",
        "category": "阅读资料",
        "keywords": "赤铁矿, 三氧化二铁, Fe2O3, 矿物颜料, 氧化铁",
        "grade_level": "高中",
        "chapter": "铁及其化合物",
        "description": "用于支持“花山岩画红色颜料成分模拟探究”实验任务，可联系氧化铁、铁元素价态、矿物颜料稳定性等化学知识。",
        "resource_type": "external",
        "source_name": "新华网",
        "source_url": "https://www.news.cn/photo/2023-08/09/c_1129794963.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画历史背景与颜料资料",
        "category": "阅读资料",
        "keywords": "花山岩画, Fe2O3, 铁系矿物颜料, 骆越人",
        "grade_level": "高中",
        "chapter": "化学与传统文化",
        "description": "人民网文章中包含花山岩画作画时间、作者、颜料、数量和保护研究等信息，可作为课程阅读资料。",
        "resource_type": "external",
        "source_name": "人民网",
        "source_url": "https://paper.people.com.cn/rmzk/html/2019-03/11/content_1913150.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "普通高中化学课程标准官方资料",
        "category": "课程标准截图",
        "keywords": "普通高中化学课程标准, 核心素养, 真实情境, 传统文化",
        "grade_level": "高中",
        "chapter": "课程标准依据",
        "description": "教育部发布的普通高中课程方案和课程标准，可作为本系统课程资源建设、课程依据和教学目标设计的官方来源。",
        "resource_type": "external",
        "source_name": "教育部",
        "source_url": "https://www.moe.gov.cn/srcsite/A26/s8001/202006/t20200603_462199.html",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画保护材料与岩体修复资料",
        "category": "阅读资料",
        "keywords": "岩画保护, 水硬性石灰, 岩体裂隙, 文物保护材料",
        "grade_level": "高中",
        "chapter": "材料化学与文物保护",
        "description": "新华网关于花山岩画保护工作的报道，可用于设计“岩画风化因素探究”“保护材料选择”等教学任务。",
        "resource_type": "external",
        "source_name": "新华网",
        "source_url": "https://www.xinhuanet.com/politics/2016-07/15/c_1119228123.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "CCTV 左江花山岩画专题资源",
        "category": "实验视频",
        "keywords": "花山岩画, 世界文化遗产, 视频资源, 课程导入",
        "grade_level": "高中",
        "chapter": "课程导入与拓展观看",
        "description": "CCTV 关于左江花山岩画的专题页面，可作为课程视频导入和二维码拓展资源。",
        "resource_type": "external",
        "source_name": "CCTV",
        "source_url": "https://tv.cctv.com/yskd/special/hsyh/m/index.shtml",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画化学课程学习单模板",
        "category": "学习单",
        "keywords": "学习单, 氧化铁, 赤铁矿, 花山岩画, 化学探究",
        "grade_level": "高中",
        "chapter": "铁及其化合物",
        "description": "系统自动生成的本地学习单模板，用于学生记录花山岩画颜料成分、化学原理和实验探究问题。",
        "resource_type": "local",
        "source_name": "系统内置资源",
        "source_url": None,
        "file_path": "uploads/resources/huashan_chemistry_worksheet.md",
        "is_recommended": True,
    },
    {
        "title": "碳酸盐岩石酸蚀模拟实验记录表",
        "category": "学习单",
        "keywords": "碳酸钙, 酸蚀, 岩体风化, 化学平衡, 实验记录",
        "grade_level": "高中",
        "chapter": "化学反应原理与物质变化",
        "description": "系统自动生成的实验记录表，用于学生记录酸性条件下碳酸盐岩石模拟样品的变化现象和数据分析。",
        "resource_type": "local",
        "source_name": "系统内置资源",
        "source_url": None,
        "file_path": "uploads/resources/carbonate_acid_erosion_record.md",
        "is_recommended": True,
    },
    {
        "title": "花山岩画课程资源建设清单",
        "category": "教学课件",
        "keywords": "课程资源, 校本课程, 花山岩画, 化学教学",
        "grade_level": "高中",
        "chapter": "校本课程开发",
        "description": "系统自动生成的课程资源建设清单，便于教师整理课程图片、学习单、实验资料、视频二维码和成果材料。",
        "resource_type": "local",
        "source_name": "系统内置资源",
        "source_url": None,
        "file_path": "uploads/resources/course_resource_checklist.md",
        "is_recommended": True,
    },
]


KNOWLEDGE_CARD_SEEDS = [
    {
        "title": "矿物颜料与植物颜料的稳定性差异",
        "chemistry_point": "无机矿物颜料、有机植物色素、晶体结构与化学稳定性",
        "cultural_context": "花山岩画长期暴露于户外崖壁，仍能保留赭红色，与其主要采用无机矿物颜料有关。",
        "principle_explanation": "矿物颜料多为金属氧化物、硫化物、碳酸盐等无机化合物，常属于离子晶体或原子晶体，键能较大，耐光照、雨水和弱酸碱环境。植物颜料多含共轭双键或芳香环，易受光照、氧气、酸碱和微生物作用发生氧化分解或异构化，因此耐候性较差。",
        "related_experiment": "矿物颜料耐腐蚀性探究",
        "teaching_suggestion": "可让学生从物质类别、晶体类型、化学键强弱和户外保存环境四个角度解释岩画不易褪色的原因。",
        "keywords": "矿物颜料,植物颜料,耐候性,晶体结构,化学稳定性",
    },
    {
        "title": "赭石赤铁矿与三氧化二铁颜料",
        "chemistry_point": "Fe2O3、赤铁矿、铁系矿物颜料、晶格能",
        "cultural_context": "左江花山岩画以赭红色为主色调，红色主颜料可联系赭石、赤铁矿和三氧化二铁。",
        "principle_explanation": "赭石主要成分为三氧化二铁 Fe2O3，天然赤铁矿常见 α-Fe2O3 晶型，晶格结构致密、晶格能较高，难溶于水，常温下不易与纯水、弱酸、弱碱反应，因此适合作为户外长期彩绘颜料。Fe2O3 也可联系高炉炼铁、防锈涂料和陶瓷色料等应用。",
        "related_experiment": "氧化铁颜料耐水耐弱酸实验",
        "teaching_suggestion": "将 Fe2O3 的颜色、稳定性、铁元素化合价和工业炼铁反应联系起来，形成从文物情境到化学知识的迁移。",
        "keywords": "赭石,赤铁矿,Fe2O3,氧化铁,铁及其化合物",
    },
    {
        "title": "炭黑软锰矿与白垩辅助颜料",
        "chemistry_point": "单质碳、MnO2、CaCO3、辅助颜料性质比较",
        "cultural_context": "花山岩画除赭红色主体外，还可引入黑色轮廓料与白色点缀料作为颜料体系讨论。",
        "principle_explanation": "炭黑属于无定形碳，常温下化学惰性强，耐候性好；软锰矿主要成分为二氧化锰 MnO2，呈黑色固体，可增强黑色涂层密实度；白垩主要成分为微晶方解石 CaCO3，可与酸和碳酸水反应，耐候性弱于赤铁矿和炭黑。",
        "related_experiment": "多种岩画颜料耐候性对比实验",
        "teaching_suggestion": "可设计表格比较 Fe2O3、C、MnO2、CaCO3 的颜色、类别、溶解性、酸反应和适用场景。",
        "keywords": "炭黑,软锰矿,MnO2,白垩,CaCO3",
    },
    {
        "title": "水飞法与矿物颜料提纯",
        "chemistry_point": "固液分离、沉降、胶体分散、物理变化",
        "cultural_context": "骆越先民制备花山岩画颜料并非简单研磨，而是可联系古代矿物提纯工艺“水飞法”。",
        "principle_explanation": "水飞法利用矿物颗粒在水中的分散、沉降速度差异和固液分离过程，去除泥沙、脉石等杂质，获得更细腻的矿物色粉。该过程主要是破碎、分散、沉降、倾析和干燥，没有新物质生成，属于物理变化。",
        "related_experiment": "水飞法制备氧化铁矿物颜料模拟",
        "teaching_suggestion": "适合与过滤、沉降、分散系、胶体和混合物分离方法联动教学。",
        "keywords": "水飞法,固液分离,沉降,矿物提纯,物理变化",
    },
    {
        "title": "石灰岩碳酸钙与喀斯特溶蚀",
        "chemistry_point": "CaCO3、碳酸水、碳酸氢钙、可逆反应",
        "cultural_context": "花山岩画绘制于临江喀斯特地貌崖壁，表层作画区与石灰岩、碳酸盐岩性质密切相关。",
        "principle_explanation": "石灰岩主要成分为 CaCO3，可与含 CO2 的天然雨水形成的碳酸水发生可逆反应：CaCO3 + CO2 + H2O ⇌ Ca(HCO3)2。碳酸氢钙可溶于水，会造成岩体表层物质缓慢流失，形成溶蚀和风化现象。",
        "related_experiment": "石灰岩遇酸腐蚀对照实验",
        "teaching_suggestion": "可结合勒夏特列原理、碳酸盐反应、喀斯特地貌形成和文物载体稳定性进行综合探究。",
        "keywords": "石灰岩,CaCO3,碳酸氢钙,喀斯特,溶蚀",
    },
    {
        "title": "二氧化硅与硅酸盐岩石结构",
        "chemistry_point": "SiO2、硅氧四面体、硅酸盐、原子晶体",
        "cultural_context": "花山崖壁深部基岩涉及硅酸盐岩和石英岩，支撑岩体稳定并影响水分渗透。",
        "principle_explanation": "二氧化硅属于原子晶体，具有空间网状结构，硬度大、熔点高、难溶于水，常温下化学性质稳定。硅酸盐矿物以硅氧四面体为基本结构单元，通过共用氧原子形成岛状、链状、层状、架状等结构，整体具有较好的耐风化能力。",
        "related_experiment": "岩石材料耐水性与耐酸性比较",
        "teaching_suggestion": "适合联系无机非金属材料、晶体结构、硅酸盐矿物和岩体保护材料。",
        "keywords": "SiO2,硅酸盐,硅氧四面体,原子晶体,无机非金属材料",
    },
    {
        "title": "岩石风化与防腐防护原理",
        "chemistry_point": "物理风化、化学风化、生物风化、物理防护、化学防护",
        "cultural_context": "左江流域高温、高湿、多雨，酸性气体、微生物和水分循环都会影响花山岩画长期保存。",
        "principle_explanation": "岩体风化可从物理风化、化学风化和生物风化分析。酸雨中的 H+ 可促进碳酸盐岩反应并加速表层流失；透明隔离涂层、裂隙填充、水性防护材料、有机硅防护剂等可通过隔水、透气、加固和减少酸性物质接触实现保护。",
        "related_experiment": "防护涂层防水透气性能比较实验",
        "teaching_suggestion": "引导学生从环境治理、岩体加固、颜料保护三个层面提出保护方案，并说明对应化学原理。",
        "keywords": "岩石风化,酸雨,防腐防护,有机硅,绿色化学",
    },
    {
        "title": "动物明胶蛋白质胶体与天然纤维",
        "chemistry_point": "蛋白质、胶体吸附、变性、纤维素、纤维鉴别",
        "cultural_context": "矿物色粉需要粘结剂才能附着在岩石表面，古代彩绘常使用动物明胶等天然有机高分子。",
        "principle_explanation": "动物明胶主要成分为蛋白质，溶于温水可形成胶体，利用胶体吸附性包裹矿物颜料颗粒并增强附着。高温、高湿、酸碱和微生物可能导致蛋白质变性，使粘结能力下降。麻、棉等植物纤维主要成分为纤维素，兽毛、蚕丝等动物纤维主要成分为蛋白质，可用燃烧法、颜色反应和缩二脲反应鉴别。",
        "related_experiment": "明胶粘结剂与蛋白质鉴别实验",
        "teaching_suggestion": "可把蛋白质性质、天然高分子、纤维素和胶体知识放入岩画颜料调和情境中教学。",
        "keywords": "动物明胶,蛋白质,胶体,纤维素,天然纤维",
    },
]


EXPERIMENT_TASK_SEEDS = [
    {
        "title": "矿物颜料耐腐蚀性探究",
        "theme": "赤铁矿颜料稳定性与花山岩画不褪色原因",
        "objective": "验证氧化铁颜料难溶于水、耐弱醋酸腐蚀的特性，解释花山岩画红色颜料长期稳定保存的化学原因。",
        "principle": "Fe2O3 是较稳定的铁氧化物，常温下与纯水、弱酸几乎不反应；仅在高温、强酸或强还原条件下明显变化。可用 KSCN 检测溶液中是否有微量 Fe3+ 溶出。",
        "materials": "氧化铁粉末、蒸馏水、0.1 mol/L 稀醋酸、0.1 mol/L KSCN 溶液、试管、试管架、药匙、胶头滴管、量筒、电子天平、玻璃棒。",
        "steps": "1. 取两支试管编号 A、B，分别加入约 0.5 g 氧化铁粉末。\n2. A 管加入 5.0 mL 蒸馏水，B 管加入 5.0 mL 0.1 mol/L 稀醋酸，振荡 30 s 后静置 5 min。\n3. 观察溶解情况、颜色变化、是否产生气泡。\n4. 分别取上层清液 1 mL，滴加 KSCN 溶液，观察是否出现血红色。\n5. 比较两组现象，分析氧化铁颜料稳定性。",
        "safety_notice": "稀醋酸避免接触皮肤和眼睛；氧化铁粉末避免吸入；废液和固体残渣集中回收。",
        "questions": "1. 氧化铁遇水和稀醋酸无明显变化，对应花山岩画哪一实际现象？\n2. 如果 KSCN 未显血红色，说明什么？\n3. 为什么矿物颜料比植物颜料更适合户外岩画？",
        "submit_requirement": "提交现象记录表、KSCN 检测结果、稳定性分析和岩画保护解释。",
        "status": "published",
    },
    {
        "title": "石灰岩遇酸腐蚀对照实验",
        "theme": "酸雨对碳酸盐岩体的影响",
        "objective": "比较蒸馏水、弱酸、较强酸对石灰岩样品的腐蚀差异，理解酸雨对石灰岩崖壁和文物载体的危害。",
        "principle": "石灰岩主要成分 CaCO3，可与酸反应生成可溶性钙盐、水和 CO2。H+ 浓度越高，反应越明显，宏观表现为气泡、质量下降和表面侵蚀。",
        "materials": "石灰岩碎石或碳酸钙样品、蒸馏水、0.1 mol/L 稀醋酸、1 mol/L 稀盐酸、试管、镊子、量筒、秒表、电子天平、pH 试纸或 pH 计。",
        "steps": "1. 取三支试管编号甲、乙、丙，分别加入质量相近的石灰岩碎石。\n2. 依次加入 5.0 mL 蒸馏水、5.0 mL 稀醋酸、5.0 mL 稀盐酸，同时计时。\n3. 记录气泡产生时间、气泡速率、岩石表面变化、溶液变化和质量变化。\n4. 反应 3-5 min 后比较三组差异，分析酸度与腐蚀速率关系。",
        "safety_notice": "稀盐酸具有腐蚀性和挥发性，操作时佩戴护目镜和手套；试管口不要对人；废液统一回收。",
        "questions": "1. 哪组反应最明显？原因是什么？\n2. 酸雨为什么会危害石灰岩崖壁？\n3. 如何从环境治理角度降低岩画风化风险？",
        "submit_requirement": "提交对照实验数据表、现象照片、离子方程式和文物保护启示。",
        "status": "published",
    },
    {
        "title": "水飞法制备氧化铁矿物颜料模拟",
        "theme": "古代矿物颜料提纯工艺与混合物分离",
        "objective": "模拟水飞法的分散、沉降、倾析和干燥过程，理解矿物颜料提纯属于物理变化。",
        "principle": "不同粒径和密度的固体颗粒在水中的沉降速度不同，可通过搅拌分散、静置沉降和倾析实现颗粒分级与杂质分离。",
        "materials": "氧化铁粉末或红色矿物粉、细砂或泥土、蒸馏水、烧杯、玻璃棒、滤纸、漏斗、蒸发皿、电子天平。",
        "steps": "1. 将氧化铁粉末与少量细砂混合，加入水中充分搅拌。\n2. 静置短时间后，将上层较细悬浊液倾入另一烧杯。\n3. 重复沉降和倾析，比较粗颗粒沉淀和细颜料悬浊液。\n4. 过滤或蒸发干燥，获得较细色粉。\n5. 记录各步骤中物质状态变化，判断是否生成新物质。",
        "safety_notice": "粉末操作避免吸入；玻璃仪器轻拿轻放；干燥加热需由教师指导。",
        "questions": "1. 水飞法利用了哪些混合物分离原理？\n2. 为什么该工艺属于物理变化？\n3. 颗粒细度会如何影响颜料附着和显色？",
        "submit_requirement": "提交流程图、分离前后样品对比、物理变化判断依据和改进建议。",
        "status": "published",
    },
    {
        "title": "明胶粘结剂与蛋白质鉴别实验",
        "theme": "天然高分子胶体在岩画颜料调和中的作用",
        "objective": "认识动物明胶的蛋白质本质和胶体吸附作用，并通过简单实验鉴别蛋白质与植物纤维。",
        "principle": "明胶主要成分为蛋白质，温水中可形成胶体并包裹矿物颗粒。蛋白质受热、酸碱或某些试剂作用会变性；蛋白质可通过燃烧气味、颜色反应或缩二脲反应鉴别。",
        "materials": "明胶溶液、氧化铁粉末、棉线、毛线或蚕丝、酒精灯、镊子、NaOH 溶液、稀 CuSO4 溶液、试管、滴管。",
        "steps": "1. 用温水配制少量明胶溶液，加入氧化铁粉末，观察分散和附着情况。\n2. 加热少量明胶溶液，观察凝聚或变性现象。\n3. 选取棉线和毛线进行燃烧法鉴别，记录气味和灰烬状态。\n4. 在教师指导下用 NaOH 和稀 CuSO4 对蛋白质样品进行缩二脲反应，观察紫色现象。\n5. 分析明胶作为颜料粘结剂的优点与局限。",
        "safety_notice": "燃烧实验远离易燃物，余火完全熄灭；NaOH 具有腐蚀性，避免接触皮肤；试剂用量要少。",
        "questions": "1. 明胶为什么能增强矿物颜料附着？\n2. 高温高湿环境会如何影响明胶粘结层？\n3. 如何区分植物纤维和动物纤维？",
        "submit_requirement": "提交实验现象记录、蛋白质鉴别结论、明胶使用风险分析和岩画保护建议。",
        "status": "published",
    },
    {
        "title": "防护涂层防水透气性能比较实验",
        "theme": "绿色保护材料与岩画防护方案设计",
        "objective": "比较不同水性防护材料对模拟岩石表面的防水性、透明度和可逆性影响，理解文物保护材料选择原则。",
        "principle": "透明隔离涂层可通过物理屏障减少水分和酸性气体接触岩体；文物保护材料还需考虑透气性、透明性、耐候性和可逆性，避免遮挡或损伤原貌。",
        "materials": "石膏片或小石板、清水、稀醋酸、PVA 胶水、淀粉浆、丙烯酸乳液或水性透明涂料、滴管、量筒、记录表。",
        "steps": "1. 准备多块大小相近的模拟岩石片，分别涂覆不同材料，保留空白对照。\n2. 干燥后滴加等量清水，记录水滴铺展和渗透时间。\n3. 滴加少量稀醋酸，观察表面变化。\n4. 比较透明度、附着性、是否易去除和防水效果。\n5. 建立材料评价表，提出适合岩画保护的材料选择建议。",
        "safety_notice": "不得将任何材料涂抹在真实文物或岩画表面；酸液少量使用并集中回收。",
        "questions": "1. 为什么岩画保护材料既要防水又要透气？\n2. 透明性和可逆性为什么重要？\n3. 绿色化学理念对文物保护材料有什么要求？",
        "submit_requirement": "提交防护性能评分表、对照实验照片、材料选择理由和保护方案。",
        "status": "published",
    },
]


def make_user(username, password, real_name, role, class_name="", email=""):
    user = User(
        username=username,
        real_name=real_name,
        role=role,
        class_name=class_name,
        email=email,
        status="active",
    )
    user.set_password(password)
    return user


def ensure_default_users():
    defaults = [
        ("admin", "admin123", "系统管理员", "admin", "", "admin@example.com"),
        ("teacher", "teacher123", "化学教师", "teacher", "高一年级", "teacher@example.com"),
        ("student", "student123", "示例学生", "student", "高一1班", "student@example.com"),
    ]
    for username, password, real_name, role, class_name, email in defaults:
        if not User.query.filter_by(username=username).first():
            db.session.add(make_user(username, password, real_name, role, class_name, email))
    db.session.commit()


def migrate_course_resource_table():
    rows = db.session.execute(db.text("PRAGMA table_info(course_resources)")).fetchall()
    existing = {row[1] for row in rows}
    for column_name, column_type in RESOURCE_COLUMNS.items():
        if column_name not in existing:
            db.session.execute(db.text(f"ALTER TABLE course_resources ADD COLUMN {column_name} {column_type}"))
    db.session.commit()


def create_resource_files():
    os.makedirs(Config.RESOURCE_UPLOAD_FOLDER, exist_ok=True)
    for filename, content in RESOURCE_FILES.items():
        path = os.path.join(Config.RESOURCE_UPLOAD_FOLDER, filename)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)


def seed_course_resources():
    teacher = User.query.filter_by(username="teacher").first() or User.query.filter_by(username="admin").first()
    for data in RESOURCE_SEEDS:
        existing = CourseResource.query.filter_by(title=data["title"]).first()
        if existing:
            for key in ["source_url", "source_name", "resource_type", "file_path"]:
                if not getattr(existing, key, None) and data.get(key):
                    setattr(existing, key, data[key])
            continue
        db.session.add(CourseResource(uploader_id=teacher.id if teacher else None, **data))
    db.session.commit()


def seed_knowledge_cards():
    teacher = User.query.filter_by(username="teacher").first() or User.query.filter_by(username="admin").first()
    for data in KNOWLEDGE_CARD_SEEDS:
        if KnowledgeCard.query.filter_by(title=data["title"]).first():
            continue
        db.session.add(KnowledgeCard(creator_id=teacher.id if teacher else None, **data))
    db.session.commit()


def seed_experiment_tasks():
    teacher = User.query.filter_by(username="teacher").first() or User.query.filter_by(username="admin").first()
    for data in EXPERIMENT_TASK_SEEDS:
        if ExperimentTask.query.filter_by(title=data["title"]).first():
            continue
        db.session.add(ExperimentTask(publisher_id=teacher.id if teacher else None, **data))
    db.session.commit()


def seed_settings():
    defaults = [
        ("school_name", "崇左花山岩画化学校本课程基地", "学校或课程基地名称"),
        ("course_theme", "花山岩画矿物颜料与岩体保护", "系统默认课程主题"),
        ("contact_email", "chemistry@example.com", "课程组联系邮箱"),
    ]
    for key, value, description in defaults:
        if not SystemSetting.query.filter_by(setting_key=key).first():
            db.session.add(SystemSetting(setting_key=key, setting_value=value, description=description, updated_at=datetime.utcnow()))
    db.session.commit()


def init_database(flask_app, verbose=True):
    with flask_app.app_context():
        os.makedirs(os.path.join(flask_app.root_path, "database"), exist_ok=True)
        os.makedirs(Config.RESOURCE_UPLOAD_FOLDER, exist_ok=True)
        db.create_all()
        migrate_course_resource_table()
        ensure_default_users()
        seed_settings()
        create_resource_files()
        seed_course_resources()
        seed_knowledge_cards()
        seed_experiment_tasks()
        if verbose:
            print("数据库兼容迁移完成。")
            print("课程资源种子数据已写入，已有同名资源不会重复插入。")
            print("知识卡片与实验任务补充内容已写入，已有同名内容不会重复插入。")
            print("本地资源文件目录：uploads/resources/")
            print("默认账号：admin/admin123，teacher/teacher123，student/student123")


if __name__ == "__main__":
    from app import app as flask_app

    print("初始化脚本执行完成。应用导入时已完成数据库兼容迁移和课程资源种子数据检查。")
