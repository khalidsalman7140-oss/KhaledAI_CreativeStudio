# -*- coding: utf-8 -*-
"""مكتبة التصاميم القابلة للتوسع.

الهيكل يدعم عشرات الآلاف من العناصر: كل تصميم عبارة عن وصف برمجي (generator)
يولَّد عند الحاجة، بالإضافة إلى أصول خارجية يمكن إضافتها في assets/designs.
لا ندّعي عددًا غير موجود فعليًا: count_items() يحسب العدد الحقيقي.
"""
import math, os, json

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

CATEGORIES = {
    "romance":      {"title_ar": "الحب والرومانسية",   "items": ["قلب متوهج","قلب ثلاثي الأبعاد","وردة حمراء","باقة ورود","خاتم وحبة ماس","شموع رومانسية","وردة متساقطة","قلبان متشابكان","هدية مزخرفة","مشهد غروب رومانسي"]},
    "flowers":      {"title_ar": "الزهور والطبيعة",    "items": ["وردة حمراء","وردة بيضاء","وردة صفراء","ياسمين","توليب","زهرة كرز","حديقة زهور","شجرة موسمية","فراشة ملونة","أوراق نباتية","بتلات متساقطة"]},
    "names":        {"title_ar": "الأسماء والزخارف",   "items": ["اسم مزخرف بالذهب","اسم محاط بالورود","اسم مع الفراشات","اسم مضيء","اسم فضائي","اسم ثلاثي الأبعاد"]},
    "space":        {"title_ar": "الفضاء والكون",      "items": ["كوكب زحل","كوكب الأرض","مجرّة حلزونية","نجم متلألئ","مذنّب","سديم ملوّن","ثقب أسود","مدار كواكب","شهاب","صاعقة فضائية"]},
    "cars":         {"title_ar": "السيارات والمركبات", "items": ["سيارة رياضية","سيارة فاخرة","سيارة مستقبلية","دراجة نارية","طائرة نفاثة","سيارة ثلاثية الأبعاد"]},
    "people":       {"title_ar": "الإنسان والشخصيات",  "items": ["رجل فني","امرأة فنية","شخصية كرتونية","نموذج بشري ثلاثي الأبعاد"]},
    "buildings":    {"title_ar": "الهندسة والمباني",   "items": ["منزل عصري","عمارة سكنية","برج شاهق","قصر فاخر","جسر معلق","غرفة داخلية","حديقة معمارية"]},
    "shapes":       {"title_ar": "الأشكال الفنية",     "items": ["قلب هندسي","نجمة خماسية","حلزون ذهبي","مكعب","كرة","هرم","شكل هندسي مركّب","فراكتال"]},
    "backgrounds":  {"title_ar": "الخلفيات",           "items": ["خلفية رومانسية","خلفية فاخرة","خلفية فضائية","خلفية طبيعية","خلفية ليلية","خلفية مضيئة متحركة"]},
    "effects":      {"title_ar": "المؤثرات البصرية",   "items": ["جسيمات متوهجة","شرارات","دخان","ضباب","صواعق","انعكاسات","ظلال سينمائية","ذهب","فضة","بلّور"]},
    "occasions":    {"title_ar": "المناسبات والهدايا", "items": ["بطاقة عيد ميلاد","تهنئة مزخرفة","بطاقة هدية","بطاقة زفاف"]},
    "creative":     {"title_ar": "الإبداع الحر",       "items": ["لوحة حرة","مزيج فني"]},
}

def count_items():
    """العدد الحقيقي الفعلي للعناصر المعرّفة حاليًا."""
    return sum(len(c["items"]) for c in CATEGORIES.values())

def load_external_designs():
    """تحميل تصاميم إضافية من assets/designs/*.json عند وجودها."""
    d = os.path.join(ASSETS, "designs")
    out = []
    if os.path.isdir(d):
        for fn in os.listdir(d):
            if fn.endswith(".json"):
                try:
                    with open(os.path.join(d, fn), encoding="utf-8") as f:
                        data = json.load(f)
                    out.append(data)
                except Exception:
                    pass
    return out

def all_items():
    items = []
    for cat, c in CATEGORIES.items():
        for name in c["items"]:
            items.append({"category": cat, "category_ar": c["title_ar"], "name": name})
    return items

def search(query):
    q = query.strip().lower()
    if not q:
        return all_items()
    return [i for i in all_items() if q in i["name"].lower() or q in i["category_ar"]]
