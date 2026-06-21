import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from framework.config import ProjectConfig, PreprocessStep, AnnotationLine

_LEARN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


iron_ore = ProjectConfig(
    name="LIBS铁矿石品位预测",
    description="LIBS铁矿石品位预测 - 数据分析全流程",
    technique="LIBS",
    data_path=os.path.join(_LEARN, "LIBS铁矿石品位预测", "数据集", "铁矿石LIBS光谱数据集.xlsx"),
    data_sheet=None,
    target_col="Fe_Grade(%)",
    target_label="Fe品位", xlabel="波长 (nm)", unit="%",
    load_meta_cols=["Sample_ID", "Fe_Grade(%)", "Si(%)", "Ca(%)", "Al(%)", "Mg(%)"],
    preprocessing=[
        PreprocessStep("ALS背景扣除", "ALS背景扣除", params={"lam": 1e7, "p": 0.005, "n_iter": 15},
                       fig_name="02_背景扣除效果.png"),
        PreprocessStep("内标归一化", "内标归一化", params={"ref_wl": 404.6, "window": 3},
                       fig_name="03_归一化效果.png"),
    ],
    annotation_lines=[
        AnnotationLine(344.1, "Fe I"), AnnotationLine(358.1, "Fe I"),
        AnnotationLine(373.5, "Fe I"), AnnotationLine(382.0, "Fe I"),
        AnnotationLine(386.5, "Fe I"), AnnotationLine(404.6, "Fe I"),
        AnnotationLine(438.4, "Fe I"), AnnotationLine(288.2, "Si I"),
        AnnotationLine(393.4, "Ca II"), AnnotationLine(394.4, "Al I"),
        AnnotationLine(285.2, "Mg I"),
    ],
    pls_coef_annotations=[
        AnnotationLine(344.1, "Fe I"), AnnotationLine(358.1, "Fe I"),
        AnnotationLine(373.5, "Fe I"), AnnotationLine(382.0, "Fe I"),
        AnnotationLine(386.5, "Fe I"), AnnotationLine(404.6, "Fe I"),
        AnnotationLine(438.4, "Fe I"),
    ],
    raw_spectra_title="图01 原始LIBS光谱",
    raw_spectra_fig="01_原始LIBS光谱",
    high_low_title="光谱对比(高低品位)",
    high_low_fig="04_光谱对比(高低品位)",
    pca_color_label="Fe品位 (%)",
    use_crossval_only=True,
)

soil_heavy_metal = ProjectConfig(
    name="LIBS土壤重金属预测",
    description="LIBS土壤重金属(Pb)预测 - 完整分析流程",
    technique="LIBS",
    data_path=os.path.join(_LEARN, "LIBS土壤重金属预测", "数据集", "土壤LIBS光谱数据集.xlsx"),
    data_sheet=["光谱数据", "浓度数据"],
    target_col="Pb_mg_kg",
    target_label="Pb含量", xlabel="波长 (nm)", unit="mg/kg",
    load_meta_cols=["样品编号"],
    wavelength_parser=lambda c: float(c),
    preprocessing=[
        PreprocessStep("窗口最小值背景扣除", "窗口最小值背景扣除", params={"window": 50},
                       fig_name="02_背景扣除效果.png"),
        PreprocessStep("内标归一化", "内标归一化", params={"ref_wl": 288.2, "window": 3},
                       fig_name="03_归一化效果.png"),
    ],
    annotation_lines=[
        AnnotationLine(283.3, "Pb"), AnnotationLine(405.8, "Pb"),
        AnnotationLine(324.7, "Cu"), AnnotationLine(213.9, "Zn"),
        AnnotationLine(288.2, "Si"), AnnotationLine(422.7, "Ca"),
        AnnotationLine(344.1, "Fe"), AnnotationLine(589.0, "Na"),
    ],
    raw_spectra_title="图01 原始LIBS光谱",
    raw_spectra_fig="01_原始LIBS光谱",
    high_low_title="高低Pb含量光谱对比",
    high_low_fig="04_光谱对比(高低Pb)",
    pca_color_label="Pb (mg/kg)",
    use_crossval_only=True,
)

coal_ash = ProjectConfig(
    name="NIR煤炭灰分预测",
    description="NIR煤炭灰分含量预测 - 一键运行",
    technique="NIR",
    data_path=os.path.join(_LEARN, "NIR煤炭灰分预测", "数据集", "煤炭NIR光谱数据集.xlsx"),
    data_sheet="NIR_Data",
    target_col="Ash",
    target_label="灰分", xlabel="波长 (nm)", unit="%",
    has_group=True, group_col="CoalType",
    group_labels={"烟煤": 0, "无烟煤": 1, "褐煤": 2},
    group_colors={0: "black", 1: "gray", 2: "brown"},
    preprocessing=[
        PreprocessStep("MSC校正", "MSC校正", fig_name="02_MSC校正.png"),
        PreprocessStep("SG二阶导数", "SG二阶导数",
                       params={"window_length": 15, "polyorder": 3, "deriv": 2},
                       fig_name="03_SG二阶导数.png"),
    ],
    annotation_lines=[
        AnnotationLine(1420, "Al-O"), AnnotationLine(1450, "O-H"),
        AnnotationLine(1940, "O-H"), AnnotationLine(2200, "Al-O"),
        AnnotationLine(2260, "Si-O"), AnnotationLine(2300, "C-H"),
    ],
    raw_spectra_title="原始NIR光谱（按煤种）", raw_spectra_fig="01_原始光谱",
    high_low_title="", high_low_fig="",
    pca_color_label="灰分 (%)",
    use_crossval_only=False,
)

wine_alcohol = ProjectConfig(
    name="NIR葡萄酒酒精预测",
    description="NIR葡萄酒酒精含量预测 - 一键运行",
    technique="NIR",
    data_path=os.path.join(_LEARN, "NIR葡萄酒酒精预测", "数据集", "葡萄酒NIR光谱数据集.xlsx"),
    data_sheet="NIR_Data",
    target_col="Alcohol",
    target_label="酒精", xlabel="波长 (nm)", unit="%",
    has_group=True, group_col="Type",
    group_labels={"Red": 1, "White": 0},
    group_colors={1: "red", 0: "gold"},
    preprocessing=[
        PreprocessStep("SNV校正", "SNV校正", fig_name="02_SNV校正.png"),
        PreprocessStep("SG滤波", "SG滤波", params={"window_length": 11, "polyorder": 3, "deriv": 0},
                       fig_name="03_SG滤波.png"),
    ],
    annotation_lines=[
        AnnotationLine(960, "O-H"), AnnotationLine(1050, "O-H"),
        AnnotationLine(1190, "C-H"), AnnotationLine(1410, "O-H"),
    ],
    raw_spectra_title="原始NIR光谱（红 vs 白）", raw_spectra_fig="01_原始光谱",
    high_low_title="", high_low_fig="",
    pca_color_label="酒精 (%)",
    use_crossval_only=False,
)

wheat_protein = ProjectConfig(
    name="NIR小麦蛋白质预测",
    description="近红外(NIR)小麦蛋白质预测 - 一键运行",
    technique="NIR",
    data_path=os.path.join(_LEARN, "NIR小麦蛋白质预测", "数据集", "小麦NIR光谱数据集.xlsx"),
    data_sheet="NIR_Data",
    target_col="Protein",
    target_label="蛋白质", xlabel="波长 (nm)", unit="%",
    preprocessing=[
        PreprocessStep("SG滤波", "SG滤波", params={"window_length": 11, "polyorder": 3, "deriv": 0},
                       fig_name="02_SG滤波效果.png"),
    ],
    annotation_lines=[
        AnnotationLine(1450, "O-H"), AnnotationLine(1500, "N-H"),
        AnnotationLine(1940, "O-H"), AnnotationLine(2050, "N-H"),
        AnnotationLine(2300, "C-H"),
    ],
    raw_spectra_title="原始NIR光谱", raw_spectra_fig="01_原始光谱",
    high_low_title="", high_low_fig="",
    pca_color_label="蛋白质 (%)",
    use_crossval_only=False,
)

soil_organic = ProjectConfig(
    name="Raman土壤有机质预测",
    description="拉曼光谱预测土壤有机质含量 - 完整分析流程",
    technique="Raman",
    data_path=os.path.join(_LEARN, "Raman土壤有机质预测", "数据集", "土壤拉曼光谱数据集.xlsx"),
    data_sheet="光谱数据",
    target_col="有机质含量(%)",
    target_label="有机质", xlabel="拉曼位移 (cm⁻¹)", unit="%",
    load_meta_cols=["样品编号"],
    wavelength_parser=lambda c: float(c),
    preprocessing=[
        PreprocessStep("宇宙射线去除", "宇宙射线去除", params={"kernel_size": 7, "threshold": 5},
                       fig_name="02_宇宙射线去除.png"),
        PreprocessStep("ALS背景扣除", "ALS背景扣除", params={"lam": 1e7, "p": 0.005, "n_iter": 20},
                       fig_name="03_荧光背景扣除.png", fig_description="ALS荧光背景扣除"),
        PreprocessStep("SG平滑", "SG平滑", params={"window_length": 11, "polyorder": 2, "deriv": 0},
                       fig_name="04_SG平滑与归一化.png", fig_description="SG平滑+SNV归一化"),
    ],
    annotation_lines=[
        AnnotationLine(464, "Si-O"), AnnotationLine(712, "CaCO₃"),
        AnnotationLine(1086, "CaCO₃"), AnnotationLine(1450, "CH₂"),
        AnnotationLine(1580, "C=C"), AnnotationLine(1700, "C=O"),
        AnnotationLine(2920, "C-H"),
    ],
    raw_spectra_title="图1 原始拉曼光谱", raw_spectra_fig="01_原始拉曼光谱",
    high_low_title="", high_low_fig="",
    pca_color_label="有机质 (%)",
    use_crossval_only=False,
)

water_cod = ProjectConfig(
    name="UVVis水体COD预测",
    description="UV-Vis光谱水体COD预测 - 完整分析流程",
    technique="UV-Vis",
    data_path=os.path.join(_LEARN, "UVVis水体COD预测", "数据集", "水体UVVis光谱数据集.xlsx"),
    data_sheet="透射率T",
    target_col="COD_mg_L",
    target_label="COD", xlabel="波长 (nm)", unit="mg/L",
    load_meta_cols=["SampleID"],
    wavelength_parser=lambda c: float(c.replace("nm", "")),
    preprocessing=[
        PreprocessStep("吸光度转换", "吸光度转换", params={}, fig_name="02_吸光度转换.png"),
        PreprocessStep("SNV校正", "SNV校正", params={}, fig_name="03_预处理效果.png",
                       fig_description="SNV去散射"),
        PreprocessStep("SG滤波", "SG滤波", params={"window_length": 15, "polyorder": 3, "deriv": 0},
                       plot=False),
    ],
    annotation_lines=[
        AnnotationLine(254, "有机物"), AnnotationLine(220, "硝酸盐"),
        AnnotationLine(440, "CDOM"),
    ],
    raw_spectra_title="图01 原始UV-Vis光谱", raw_spectra_fig="01_原始UVVis光谱",
    high_low_title="", high_low_fig="",
    pca_color_label="COD (mg/L)",
    use_crossval_only=True,
)

_all_projects = {
    "iron_ore": iron_ore,
    "soil_heavy_metal": soil_heavy_metal,
    "coal_ash": coal_ash,
    "wine_alcohol": wine_alcohol,
    "wheat_protein": wheat_protein,
    "soil_organic": soil_organic,
    "water_cod": water_cod,
}
