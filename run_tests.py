import pytest
from Config import config
from Common.log import clear_root_handlers, logger, setup_console_logging

if __name__ == "__main__":
    setup_console_logging()
    config.get_runtime_parameter()
    if len(config.RunConfig.eitor_path) == 0:
        logger.error("请输入正确的路径")
        exit(1)
    clear_root_handlers()
    if config.RunConfig.special_case != "no":
        if config.RunConfig.special_case == "rerun_last_failed":
            pytest.main(["--last-failed", "--alluredir=./Test_report/allure-results", "-s", "--clean-alluredir",
                         "--instafail", "--tb=line"])
        else:
            pytest.main(["--alluredir=./Test_report/allure-results", "-s", "--clean-alluredir", "--dist", "loadgroup", "--cache-clear",
                         "--instafail", "--tb=line",
                         "-k=%s" % config.RunConfig.special_case,
                         "--count=%d" % int(config.RunConfig.repeat_count)])
    else:
        pytest.main(["--alluredir=./Test_report/allure-results", "-s", "--clean-alluredir", "--dist", "loadgroup",
                     "--cache-clear",
                     "--instafail", "--tb=line",
                     "-k=%s" % config.RunConfig.mark,
                     "--count=%d" % int(config.RunConfig.repeat_count)])
    print("[run_tests] pytest.main finished",flush=True)
    config.configure_allure_environment()
    print("[run_tests] configure_allure_environment finished",flush=True)