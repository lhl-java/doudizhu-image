# 当前状态发布

本项目唯一公开目标为 `lhl-java/doudizhu-image`，当前本地根为 `E:/work/doudizhu-image`。只有本任务根协调者提交和推送，本项目与其他仓库独立。

2026-11-11 用户明确要求正常提交和普通 push：不得 force、reset/clean、创建无父快照替换历史或改写历史。此要求替代原无父提交和 force-with-lease 流程。历史发布清单、回执保留其原固定批次意义，不改写旧证明。

发布前核对远端地址、当前账号、仓库所有者与公开可见性、实际远端 SHA 和本地差异，只纳入本项目亲自核实的成果、来源、验收和交接。候选版可以保存，但必须标“待用户审核”，不得将静态检查、旧版本浏览器观察或候选提交说成整款美术终验通过。

当前美术范围确认与预览修复批次清单在 `docs/REVIEW_PUBLICATION_MANIFEST_20261128_art_scope.json`，列出本批除自身外文件的大小、SHA256与Git blob；由 `python tools/freeze_review_manifest.py --date 20261128 --batch art_scope` 生成。用户已明确客户端不在本次交付范围，候选仍待真人美术审核。同日使用独立批次名保留已发布清单；`docs/REVIEW_PUBLICATION_MANIFEST_20261128_followup.json`保留上一轮参考与入口续修意义；`docs/REVIEW_PUBLICATION_MANIFEST_20261128.json`仍是原像素预览批次。旧批次清单和 `docs/PUBLISH_SNAPSHOT.json` 保留原固定批次意义，不代表当前增量。正式图片和来源保真，离线派生预览另存来源记录，不使用 Git LFS。阶段候选正常提交push不等于整款正式发布；母库引用待整款验收确认后再统一核对，当前不修改其他仓库。

普通 push 后重新读取远端 SHA，确认与本地提交相同，核对远端提交树及本批文件 blob。只有获得真实回执才报告推送成功；权限不足或网络失败如实记录，不切换账号、覆盖远端或宣称已推送。

当前用户要求不用 Computer Use、CUA、sky 或其他浏览器/桌面自动化。仅进行文件、数据、来源和 Git 检查；人工判断由用户通过准备好的审核入口完成。
