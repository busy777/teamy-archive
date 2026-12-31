# 测试

推送前运行，全部通过才可推送：

```bash
python3 tests/validate-archive.py
PYTHONPATH=$PWD/pylibs python3 tests/regression-test.py
```

- validate-archive.py：条目 ID 唯一、编号连续、重复主链接检查
- regression-test.py：真实 Chromium 手机 390 + 桌面 1180 共 30 项（加载/搜索/筛选/随机/分页/封面）
