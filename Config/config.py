from Common.log import logger
import os
import yaml
import socket
PRO_PATH = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(PRO_PATH)
class RunConfig:
    # 运行测试用例的目录或文件
    cases_path = os.path.join(PRO_PATH, "../Test_cases")
    # 失败重跑次数
    rerun="1"
    # 图像识别模板路径
    image_path = os.path.join(PRO_PATH,"../Test_cases", "case_images")
    # 截图路径
    snapshots_path = os.path.join (PRO_PATH,"../Test_report","Snapshots")
    # 存放测试结果数据
    test_data = os.path.join(PRO_PATH,"../Test_report", "test_data")
    # 存放测试配置的路径
    test_config = os.path.join(PRO_PATH, "../Test_report", "test_config")
    # env配置
    env_config = os.path.join(PRO_PATH, "../Config")
    # allure_repot保存路径
    allure_path = os.path.join(PRO_PATH, "../Test_report", "allure-results/")
    downLoad_url_json = os.path.join(PRO_PATH, "../Test_report", "download_url.json")
    # launcher启动工具需要的配置文件模板路径
    tool_config = os.path.join(PRO_PATH, "../Src", "tool_config")
    # 存放一些资源
    src = os.path.join(PRO_PATH, "../Src")
    # 运行所需参数
    hostname = socket.gethostname()
    # 此处参数过多，省略
    # 运行配置参数
    code_path = PROJECT_ROOT
    env_configLall = {}
    env_config_param = {}
    feishu_config = {}
    # 截图路径
    auto_test_function_script_path = os.path.join(PRO_PATH, "AutoTest", "FunctionScript")
    auto_test_snapshots_path = os.path.join(auto_test_function_script_path, "Captures")
    auto_test_iron_py_log_path = os.path.join(auto_test_function_script_path, "IronPyLogs")
    auto_test_case_image_path = os.path.join(PRO_PATH, "../AutoTest", "CaseImage")
    # 其余就是各种配置
    project_path = ""
    editor_path = ""
    content_path = ""
    client_path = ""
    chaos_render_setting_path = ""
    render_pipeline_mode = "legacy"

def get_config():
    with open(os.path.join(RunConfig.env_config,"env_config.yaml"), "r", encoding="utf-8") as f:
        file_data =f.read()
        config_dict=yaml.load(file_data, Loader=yaml.FullLoader)
        return config_dict

def get_runtime_parameter():
    if os.path.exists(os.path.join(RunConfig.env_config,"runtime_parameter.yaml")):
        with open(os.path.join(RunConfig.env_config,"runtime_parameter.yaml"), "r", encoding="utf-8") as f:
            file_data =f.read()
            running_param_dict= yaml.Load(file_data, Loader=yaml.FUllLoader)
    else:
        #用于本地调试单例，缺少runtime_parameter.yam文件时生成一份默认值
        running_param_dict={
            "branch": "EngineVerify",
            "special_case":"no",
            "mark": "api_regression_test" ,"repeat_count":"1",
            "tag": "test",
            "editor_path":"" ,
            "version_build_done_time":""
            # 此处省略众多配置
        }
        with open(os.path.join(RunConfig.env_config, "runtime_parameter. yam1"), "w", encoding="utf-8") as f:
            yaml.dump(running_param_dict, f, default_flow_style=False, allow_unicode=True)
    RunConfig.branch = running_param_dict["branch"]
    RunConfig.special_case = running_param_dict["special_case"]
    RunConfig.mark = running_param_dict["mark"]
    RunConfig.repeat_count = running_param_dict["repeat_count"]
    RunConfig.tag = running_param_dict["tag"]
    RunConfig.editor_path = running_param_dict["editor_path"]
    RunConfig.version_build_done_time = running_param_dict["version_build_done_time"]
    RunConfig.graphics_api = running_param_dict["graphics_api"]
    RunConfig.render_pipeline_mode = running_param_dict.get("render_pipeline_mode", "legacy")
    RunConfig.feishu_notice = running_param_dict["feishu_notice"]
    RunConfig.special_change_id = running_param_dict["special_change_id"]
    RunConfig.chaos_version = running_param_dict["chaos_version"]
    RunConfig.project_version = running_param_dict["project_version"]
    RunConfig.chaos_path = running_param_dict["chaos_path"]
    RunConfig.chaos_project_path = running_param_dict["chaos_project_path"]
    # 省略众多参数