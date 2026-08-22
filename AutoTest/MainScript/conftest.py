import json
import os
import re
import shutil
import threading
import time
import stat
import allure
import pytest
import subprocess
import faulthandler
import zipfile
from pathlib import Path
from AutoTest.MainScript.Common import EditorAction
from Common.common_funcs import clear_command_dir, del_file, modify_tools_config,get_pids_by_names, kili_procs_by_names
from Common.switch_input_lan import change_lan
from Config import config
from Actions.BaseActions import BaseActions
from Common import p4_action, cook
from Common.log import ensure_console_handler, logger
from Common import common_funcs
from Config.config import RunConfig
from Actions import LocalGameAction
from pluggy import HookspecMarker
hookspec= HookspecMarker("pytest")
editor= None
case_name= None

@pytest.fixture(scope="session", autouse=True)
def switch_input_en():
    change_lan("EN")

@pytest.fixture(scope="session", autouse=True)
def init_setting():
    # 初始化相机位置
    chaos_editor_setting =os.path.join(config.RunConfig.project_path, r"_user_settings\chaos_editor_setting.config")
    common_funcs.del_cfg_key(chaos_editor_setting, "m_fly_camera_pos3d")
    #初始化指定LayoutConfig，用于控制视口尺寸
    src_layout_config_path= os.path.join(config.RunConfig.src, r"LayoutConfig")
    #判断editor路径下是否存在LayoutConfigs文件夹，存在则册除，然后复制 src_layout_config_path 下的文件夹到editor 路径下
    target_layout_config_path =os.path.join(config.RunConfig.editor_path, r"LayoutConfig")
    if os.path.exists(target_layout_config_path):
        common_funcs.del_folder(target_layout_config_path)
    shutil.copytree(src_layout_config_path, target_layout_config_path)

@pytest.fixture(scope="session", autouse=True)
def clear_last_test_datas():
    # todo后续多进程测试时需要确保此session只执行一次
    try:
        if os.path.exists(config.RunConfig.auto_test_snapshots_path):
            shutil.rmtree(config.RunConfig.auto_test_snapshots_path)
        os.mkdir(config.RunConfig.auto_test_snapshots_path)
        if os.path.exists(config.RunConfig.auto_test_iron_py_log_path):
            shutil.rmtree(config.RunConfig.auto_test_iron_py_log_path)
        os.mkdir(config.RunConfig.auto_test_iron_py_log_path)
        if os.path.exists(config.RunConfig.test_data):
            shutil.rmtree(config.RunConfig.test_data)
        os.mkdir(config. RunConfig.test_data)
    except Exception as e:
        logger.error("clear_Last.test_datas error: %s",e)

@pytest.fixture(scope="session", autouse=True)
@allure.step("确保资产引用文件已初始化，不存在时启动编辑器等待创建")
def init_editor_reference():
    clear_command_dir()
    level_editor_log_path= os.path.join(config.RunConfig.editor_path, "log","chaos_level_editor")
    editor_reference_db_path= os.path.join(config.RunConfig.content_path,"reference.db")
    legacy_db_path= os.path.join(config.RunConfig.content_path, "editor_reference.db")
    min_valid_db_size= 100 * 1024 * 1024
    #清理legacy db
    if os.path.exists(legacy_db_path):
        logger.warning("remove legacy editor_reference.db (superseded by reference.db)")
        del_file(legacy_db_path)
    #校验现有reference.db是否有效
    db_valid = False
    if os.path.exists(editor_reference_db_path):
        db_size =os.path.getsize(editor_reference_db_path)
        if db_size >= min_valid_db_size:
            db_valid = True
        else:
            logger.warning(
                "reference.db too small(%.2FMB < 100MB), treat as invalid, removing",
                db_size / 1024 / 1024,
            )
            del_file(editor_reference_db_path)
            # 启发式:log目录存在+reference.db有效→跳过
            if os.path.exists(level_editor_log_path) and db_valid:
                logger.info("editor Log path exist and reference.db valid, skip init_editor_reference")
                return
            level_name = "model_test"
            common_funcs.set_default_level(level_name)
            max_attempts = 5
            for attempt in range(1, max_attempts + 1):
                db_existed = os.path.exists(editor_reference_db_path)
                logger.info(
                    "init_editor_reference attempt %d/%d, db_existed=%s",
                    attempt, max_attempts, db_existed,
                )
                try:
                    level_editor = EditorAction.start_editor(world_load_timeout=480)
                    EditorAction.wait.reference_init_complete(level_editor)
                    common_funcs.kili_process_by_name(p_name="chaos_level_editor.exe")
                    logger.info("init_editor_reference attempt %d success", attempt)
                    return
                except Exception as e:
                    logger.warning("init_editor_reference attempt %d failed: %s", attempt, e)
                    common_funcs.kili_process_by_name(p_name="chaos_level_editor.exe")
                    if os.path.exists(editor_reference_db_path):
                        logger.warning("remove stale reference.db before retry")
                        del_file(editor_reference_db_path)
            logger.error("init_editor_reference failed after %d attempts, abort session", max_attempts)
            exit(1)

@pytest.fixture(scope="session", autouse=True)
def init_render_level():
    common_funcs.set_render_level("ultra")

@pytest.fixture(scope="session", autouse=True)
def bet_game_configuration():
    client_log_path= os.path.join(config.RunConfig.client_path,"log")
    #判断client_log_path下是否存在log文件，不存在就说明没启动过游戏客户端，需要启动一次生成全新的配置文件
    if not os.path.exists(client_log_path):
        logger.info("client log path:%s" % client_log_path)
        #判断本地是否存在旧的chaos_render_setting.XmL配置文件，存在就册除，确保配置文件是最新生成的
        if os.path.exists (RunConfig.chaos_render_setting_path):
            common_funcs.del_file (RunConfig.chaos_render_setting_path)
        #判断本地是否存在旧的config，存在就册除，确保本地存储的配置文件是最新生成的
        if os.path.exists(config. RunConfig.test_config):
            shutil.rmtree(config.RunConfig.test_config)
        #修改游戏语言模式为English
        common_funcs.modify_tools_config("engine",{'client': {'Language': "en"}})
        #创建存储新配置文件的文件夹
        os.makedirs(config.RunConfig.test_config)
        #开启游戏客户端，生成配置文件
        LocalGameAction.Launcher_client_and_close()
        #将新配置文件保存到本地备份
        shutil.copy(RunConfig.chaos_render_setting_path, config.RunConfig.test_config)
    else:
        logger.info("game client Log exist, skip game client start")

@pytest.fixture(scope="session", autouse=True)
def update_render_and_graphics_api(get_game_configuration):
    """Session级别:统一设置graphics_api和 render-pipeline_mode,仅执行一次。graphics_api执行前关闭Utility """
    common_funcs.killprocess_by_name(p_name="UtilityTools.exe")
    common_funcs.kill_process_by_name (p_name="chaos_config_shared_server.exe")
    logger.info("update_render_setting render_pipeline_mode: %s", RunConfig.render_pipeline_mode)
    common_funcs.set_render_pipeline_mode (RunConfig.render_pipeline_mode)
    if os.path.exists(RunConfig.chaos_render_setting_path):
        common_funcs.update_graphics_api()