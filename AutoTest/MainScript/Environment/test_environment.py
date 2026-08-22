import os
import pytest
import allure
from Common.Assert import image_assert, p4_assert

@allure.feature("环境编辑")
@pytest.mark.api_regression_test
class TestEnvironmentSC:
    @allure.title("特效查看、编辑和保存")
    @allure.description(
        """
        1、新增特效，修改特效材质
        2、保存cook，查看P4的pending文件中是否有对应数据
        """
    )
    @pytest.mark.gpu_regression
    def test_add_effect(self, start_editor_for_single_test_with_revert_and_recook):
        editor, p4 = start_editor_for_single_test_with_revert_and_recook
        script_path = os.path.join("Environment", "add_effect.py")
        result = editor.ExcuteIronPython(script_path)
        assert result == "True"

        image_name = "add_effect.png"
        template_name = os.path.join("Environment", image_name)
        pytest.assume(image_assert.assert_object_detect(template_name, image_name, desc="效果正确"))

        target_ast_name = "layout_layer.layout_block.ast"
        diff_after=["<url>/project/effect/name.effect.ast</url>"]
        pytest.assume(p4_assert.assert_p4_pending_content_add(editor, p4, target_ast_name, diff_after, need_save=True))