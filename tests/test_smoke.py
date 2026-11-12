# -*- coding: utf-8 -*-
"""اختبارات smoke: لا تتطلب كاميرا."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TestCore(unittest.TestCase):
    def test_assets_manager_counts_real_items(self):
        from khaled_studio import assets_manager as am
        n = am.count_items()
        self.assertGreater(n, 0)
        items = am.all_items()
        self.assertEqual(len(items), n)
        self.assertTrue(am.search("قلب"))
    def test_gesture_detection_shapes(self):
        from khaled_studio.gestures import detect_gesture
        class P:
            def __init__(s, x, y): s.x, s.y = x, y
        # قبضة: كل الأطراف مطوية (y أعلى من المفصل = قيمة y أصغر)
        lm = [P(0,0)]*21
        for i in range(21): lm[i] = P(0.5, 0.5)
        for t in (8,12,16,20): lm[t] = P(0.5, 0.6)
        self.assertEqual(detect_gesture(lm), "fist")
    def test_project_files_exist(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for f in ("app.py","requirements.txt","README.md","LICENSES.md","install_dependencies.bat"):
            self.assertTrue(os.path.exists(os.path.join(base, f)), f)

if __name__ == "__main__":
    unittest.main()
