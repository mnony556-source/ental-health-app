"""
نظام إدارة وتحديث محتوى DSM والمصادر العلمية
يوفر خدمات لإدارة معايير التشخيص النفسي وتحديثها تلقائياً
"""

import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import sqlite3
import os
from dataclasses import dataclass
import logging

# إعداد نظام السجلات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DSMCriterion:
    """فئة لتمثيل معيار DSM"""
    disorder_code: str
    disorder_name: str
    category: str
    criteria_text: str
    keywords: List[str]
    version: str
    severity_levels: List[str]
    risk_indicators: List[str]
    last_updated: datetime

@dataclass
class ScientificSource:
    """فئة لتمثيل مصدر علمي"""
    source_id: str
    title: str
    authors: List[str]
    publication_date: datetime
    journal: str
    abstract: str
    keywords: List[str]
    relevance_score: float
    source_url: str

class DSMManagementService:
    """خدمة إدارة محتوى DSM والمصادر العلمية"""
    
    def __init__(self, db_path: str = "dsm_database.db"):
        self.db_path = db_path
        self.current_dsm_version = "DSM-5-TR"
        self.init_database()
        self.load_initial_dsm_data()
    
    def init_database(self):
        """إنشاء قاعدة البيانات والجداول الأساسية"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # جدول معايير DSM
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dsm_criteria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                disorder_code TEXT UNIQUE NOT NULL,
                disorder_name TEXT NOT NULL,
                category TEXT NOT NULL,
                criteria_text TEXT NOT NULL,
                keywords TEXT NOT NULL,
                version TEXT NOT NULL,
                severity_levels TEXT,
                risk_indicators TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول المصادر العلمية
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scientific_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                authors TEXT NOT NULL,
                publication_date DATE,
                journal TEXT,
                abstract TEXT,
                keywords TEXT,
                relevance_score REAL,
                source_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول تحديثات النظام
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_updates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                update_type TEXT NOT NULL,
                update_description TEXT,
                version TEXT,
                update_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'completed'
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("تم إنشاء قاعدة البيانات بنجاح")
    
    def load_initial_dsm_data(self):
        """تحميل البيانات الأولية لمعايير DSM"""
        initial_criteria = [
            {
                "disorder_code": "F41.1",
                "disorder_name": "اضطراب القلق العام",
                "category": "اضطرابات القلق",
                "criteria_text": """
                أ. القلق المفرط والقلق (التوقع المخيف) حول عدد من الأحداث أو الأنشطة لمدة 6 أشهر على الأقل.
                ب. الشخص يجد صعوبة في السيطرة على القلق.
                ج. القلق والقلق مرتبطان بثلاثة (أو أكثر) من الأعراض التالية:
                1. الأرق أو الشعور بالتوتر
                2. سهولة التعب
                3. صعوبة التركيز أو فراغ الذهن
                4. التهيج
                5. توتر العضلات
                6. اضطراب النوم
                """,
                "keywords": ["قلق", "توتر", "خوف", "أرق", "تعب", "تركيز", "عضلات", "نوم"],
                "severity_levels": ["خفيف", "متوسط", "شديد"],
                "risk_indicators": ["تجنب الأنشطة", "ضعف الأداء الوظيفي", "أعراض جسدية"]
            },
            {
                "disorder_code": "F32.9",
                "disorder_name": "اضطراب اكتئابي رئيسي",
                "category": "اضطرابات المزاج",
                "criteria_text": """
                أ. خمسة (أو أكثر) من الأعراض التالية كانت موجودة خلال نفس فترة الأسبوعين:
                1. مزاج مكتئب معظم اليوم
                2. انخفاض ملحوظ في الاهتمام أو المتعة
                3. فقدان أو زيادة كبيرة في الوزن
                4. أرق أو فرط النوم
                5. الإثارة أو التأخير النفسي الحركي
                6. التعب أو فقدان الطاقة
                7. مشاعر عدم القيمة أو الذنب المفرط
                8. انخفاض القدرة على التفكير أو التركيز
                9. أفكار متكررة عن الموت
                """,
                "keywords": ["اكتئاب", "حزن", "يأس", "فقدان الاهتمام", "تعب", "ذنب", "موت", "انتحار"],
                "severity_levels": ["خفيف", "متوسط", "شديد", "مع أعراض ذهانية"],
                "risk_indicators": ["أفكار انتحارية", "عزلة اجتماعية", "ضعف الأداء", "إهمال الذات"]
            },
            {
                "disorder_code": "F43.1",
                "disorder_name": "اضطراب ما بعد الصدمة",
                "category": "اضطرابات مرتبطة بالصدمة والضغوط",
                "criteria_text": """
                أ. التعرض للموت الفعلي أو التهديد بالموت، أو الإصابة الخطيرة، أو العنف الجنسي.
                ب. وجود واحد (أو أكثر) من أعراض التطفل المرتبطة بالحدث الصادم:
                1. ذكريات مؤلمة متكررة
                2. أحلام مؤلمة متكررة
                3. ردود فعل تفارقية (فلاش باك)
                4. ضائقة نفسية شديدة
                5. ردود فعل فسيولوجية ملحوظة
                ج. تجنب مستمر للمحفزات المرتبطة بالصدمة.
                د. تغيرات سلبية في الإدراك والمزاج.
                """,
                "keywords": ["صدمة", "فلاش باك", "كوابيس", "تجنب", "خوف", "ذكريات", "قلق"],
                "severity_levels": ["حاد", "مزمن", "مع بداية متأخرة"],
                "risk_indicators": ["سلوك تجنبي شديد", "أعراض تفارقية", "ضعف الأداء الاجتماعي"]
            },
            {
                "disorder_code": "F40.1",
                "disorder_name": "الرهاب الاجتماعي",
                "category": "اضطرابات القلق",
                "criteria_text": """
                أ. خوف أو قلق ملحوظ حول واحد أو أكثر من المواقف الاجتماعية.
                ب. الشخص يخشى أن يتصرف بطريقة أو يظهر أعراض قلق ستكون محرجة.
                ج. المواقف الاجتماعية تثير الخوف أو القلق دائماً تقريباً.
                د. يتم تجنب المواقف الاجتماعية أو تحملها مع خوف أو قلق شديد.
                هـ. الخوف أو القلق غير متناسب مع التهديد الفعلي.
                و. الخوف أو القلق أو التجنب مستمر، عادة 6 أشهر أو أكثر.
                """,
                "keywords": ["رهاب", "خجل", "إحراج", "تجنب اجتماعي", "قلق اجتماعي", "خوف"],
                "severity_levels": ["خفيف", "متوسط", "شديد"],
                "risk_indicators": ["عزلة اجتماعية", "تجنب العمل", "ضعف العلاقات"]
            },
            {
                "disorder_code": "Z73.0",
                "disorder_name": "الإرهاق المهني (متلازمة الاحتراق)",
                "category": "مشاكل مرتبطة بالعمل",
                "criteria_text": """
                متلازمة ناتجة عن الضغط المهني المزمن الذي لم يتم التعامل معه بنجاح:
                1. مشاعر استنزاف الطاقة أو الإرهاق
                2. زيادة المسافة الذهنية من العمل، أو مشاعر السلبية أو السخرية المتعلقة بالعمل
                3. انخفاض الفعالية المهنية
                
                يشير الاحتراق تحديداً إلى الظواهر في السياق المهني ولا ينبغي تطبيقه لوصف التجارب في مجالات الحياة الأخرى.
                """,
                "keywords": ["إرهاق", "احتراق", "عمل", "ضغط مهني", "استنزاف", "سخرية", "فعالية"],
                "severity_levels": ["بداية", "متوسط", "شديد"],
                "risk_indicators": ["تراجع الأداء", "غياب متكرر", "مشاكل صحية", "تغيير العمل"]
            }
        ]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for criterion in initial_criteria:
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO dsm_criteria 
                    (disorder_code, disorder_name, category, criteria_text, keywords, version, severity_levels, risk_indicators)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    criterion["disorder_code"],
                    criterion["disorder_name"],
                    criterion["category"],
                    criterion["criteria_text"],
                    json.dumps(criterion["keywords"], ensure_ascii=False),
                    self.current_dsm_version,
                    json.dumps(criterion["severity_levels"], ensure_ascii=False),
                    json.dumps(criterion["risk_indicators"], ensure_ascii=False)
                ))
            except Exception as e:
                logger.error(f"خطأ في إدراج معيار {criterion['disorder_code']}: {e}")
        
        conn.commit()
        conn.close()
        logger.info("تم تحميل البيانات الأولية لمعايير DSM")
    
    def get_dsm_criteria(self, disorder_code: Optional[str] = None) -> List[DSMCriterion]:
        """الحصول على معايير DSM"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if disorder_code:
            cursor.execute('SELECT * FROM dsm_criteria WHERE disorder_code = ?', (disorder_code,))
        else:
            cursor.execute('SELECT * FROM dsm_criteria ORDER BY category, disorder_name')
        
        rows = cursor.fetchall()
        conn.close()
        
        criteria = []
        for row in rows:
            criterion = DSMCriterion(
                disorder_code=row[1],
                disorder_name=row[2],
                category=row[3],
                criteria_text=row[4],
                keywords=json.loads(row[5]),
                version=row[6],
                severity_levels=json.loads(row[7]) if row[7] else [],
                risk_indicators=json.loads(row[8]) if row[8] else [],
                last_updated=datetime.fromisoformat(row[10])
            )
            criteria.append(criterion)
        
        return criteria
    
    def search_dsm_by_symptoms(self, symptoms: List[str]) -> List[Tuple[DSMCriterion, float]]:
        """البحث في معايير DSM بناءً على الأعراض"""
        all_criteria = self.get_dsm_criteria()
        matches = []
        
        for criterion in all_criteria:
            # حساب درجة التطابق
            symptom_matches = 0
            total_keywords = len(criterion.keywords)
            
            for symptom in symptoms:
                symptom_lower = symptom.lower()
                for keyword in criterion.keywords:
                    if keyword.lower() in symptom_lower or symptom_lower in keyword.lower():
                        symptom_matches += 1
                        break
            
            if symptom_matches > 0:
                relevance_score = symptom_matches / max(len(symptoms), total_keywords)
                matches.append((criterion, relevance_score))
        
        # ترتيب النتائج حسب درجة التطابق
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches
    
    def analyze_patient_text(self, patient_text: str) -> Dict:
        """تحليل نص المريض وتحديد الاضطرابات المحتملة"""
        # استخراج الكلمات المفتاحية من النص
        keywords = self.extract_keywords_from_text(patient_text)
        
        # البحث في معايير DSM
        matches = self.search_dsm_by_symptoms(keywords)
        
        # تحليل مستوى المخاطر
        risk_level = self.assess_risk_level(patient_text, keywords)
        
        # إنشاء التحليل النهائي
        analysis = {
            "extracted_keywords": keywords,
            "potential_disorders": [],
            "risk_level": risk_level,
            "recommendations": [],
            "confidence_score": 0.0
        }
        
        # إضافة أفضل 3 تطابقات
        for criterion, score in matches[:3]:
            if score > 0.1:  # حد أدنى للثقة
                analysis["potential_disorders"].append({
                    "disorder_code": criterion.disorder_code,
                    "disorder_name": criterion.disorder_name,
                    "category": criterion.category,
                    "confidence": score,
                    "matching_symptoms": self.get_matching_symptoms(patient_text, criterion.keywords)
                })
        
        # تحديد الثقة الإجمالية
        if analysis["potential_disorders"]:
            analysis["confidence_score"] = max([d["confidence"] for d in analysis["potential_disorders"]])
        
        # إضافة التوصيات
        analysis["recommendations"] = self.generate_recommendations(analysis)
        
        return analysis
    
    def extract_keywords_from_text(self, text: str) -> List[str]:
        """استخراج الكلمات المفتاحية من النص"""
        # قائمة الكلمات المفتاحية النفسية
        psychological_keywords = [
            "قلق", "خوف", "توتر", "أرق", "اكتئاب", "حزن", "يأس", "تعب",
            "إرهاق", "ضغط", "صدمة", "كوابيس", "ذكريات", "تجنب", "عزلة",
            "غضب", "تهيج", "تركيز", "ذاكرة", "نوم", "شهية", "وزن",
            "طاقة", "اهتمام", "متعة", "ذنب", "قيمة", "موت", "انتحار",
            "رهاب", "خجل", "إحراج", "اجتماعي", "عمل", "دراسة", "علاقات"
        ]
        
        found_keywords = []
        text_lower = text.lower()
        
        for keyword in psychological_keywords:
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        return found_keywords
    
    def assess_risk_level(self, text: str, keywords: List[str]) -> str:
        """تقييم مستوى المخاطر"""
        high_risk_indicators = ["انتحار", "موت", "إيذاء", "قتل", "انهاء حياتي", "لا أريد العيش"]
        medium_risk_indicators = ["يأس", "لا فائدة", "لا أستطيع", "مستحيل", "انهيار"]
        
        text_lower = text.lower()
        
        # فحص المؤشرات عالية الخطورة
        for indicator in high_risk_indicators:
            if indicator in text_lower:
                return "عالي"
        
        # فحص المؤشرات متوسطة الخطورة
        medium_risk_count = sum(1 for indicator in medium_risk_indicators if indicator in text_lower)
        if medium_risk_count >= 2:
            return "متوسط"
        
        # فحص عدد الأعراض
        if len(keywords) >= 5:
            return "متوسط"
        elif len(keywords) >= 2:
            return "منخفض"
        
        return "منخفض"
    
    def get_matching_symptoms(self, text: str, keywords: List[str]) -> List[str]:
        """الحصول على الأعراض المطابقة"""
        matching = []
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matching.append(keyword)
        
        return matching
    
    def generate_recommendations(self, analysis: Dict) -> List[str]:
        """توليد التوصيات بناءً على التحليل"""
        recommendations = []
        
        risk_level = analysis["risk_level"]
        
        if risk_level == "عالي":
            recommendations.extend([
                "يتطلب تدخل فوري من معالج مختص",
                "يُنصح بالتواصل مع خط المساعدة النفسية",
                "قد تكون هناك حاجة لتقييم طبي عاجل",
                "يجب عدم ترك المريض وحيداً"
            ])
        elif risk_level == "متوسط":
            recommendations.extend([
                "يُنصح بجدولة موعد مع معالج نفسي خلال أسبوع",
                "يمكن الاستفادة من تقنيات الاسترخاء والتأمل",
                "يُنصح بممارسة الرياضة الخفيفة بانتظام",
                "قد تكون هناك حاجة لتقييم الأدوية مع طبيب نفسي"
            ])
        else:
            recommendations.extend([
                "يُنصح بالمتابعة مع معالج نفسي للدعم",
                "يمكن الاستفادة من تقنيات إدارة الضغوط",
                "يُنصح بالحفاظ على نمط حياة صحي",
                "يمكن الاستفادة من مجموعات الدعم"
            ])
        
        # إضافة توصيات خاصة بالاضطراب
        if analysis["potential_disorders"]:
            top_disorder = analysis["potential_disorders"][0]
            disorder_code = top_disorder["disorder_code"]
            
            if disorder_code.startswith("F41"):  # اضطرابات القلق
                recommendations.append("يُنصح بتعلم تقنيات التنفس العميق")
                recommendations.append("قد تكون العلاجات المعرفية السلوكية مفيدة")
            elif disorder_code.startswith("F32"):  # الاكتئاب
                recommendations.append("يُنصح بالحفاظ على روتين يومي منتظم")
                recommendations.append("يمكن الاستفادة من العلاج النفسي والدوائي")
            elif disorder_code.startswith("F43"):  # اضطرابات الصدمة
                recommendations.append("قد تكون هناك حاجة لعلاج متخصص للصدمة")
                recommendations.append("يُنصح بتجنب المحفزات المؤذية")
        
        return recommendations
    
    def add_scientific_source(self, source: ScientificSource):
        """إضافة مصدر علمي جديد"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO scientific_sources 
                (source_id, title, authors, publication_date, journal, abstract, keywords, relevance_score, source_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                source.source_id,
                source.title,
                json.dumps(source.authors, ensure_ascii=False),
                source.publication_date.isoformat(),
                source.journal,
                source.abstract,
                json.dumps(source.keywords, ensure_ascii=False),
                source.relevance_score,
                source.source_url
            ))
            conn.commit()
            logger.info(f"تم إضافة المصدر العلمي: {source.title}")
        except Exception as e:
            logger.error(f"خطأ في إضافة المصدر العلمي: {e}")
        finally:
            conn.close()
    
    def update_dsm_criteria(self, disorder_code: str, updated_data: Dict):
        """تحديث معايير DSM"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE dsm_criteria 
                SET disorder_name = ?, category = ?, criteria_text = ?, 
                    keywords = ?, severity_levels = ?, risk_indicators = ?, 
                    updated_at = CURRENT_TIMESTAMP
                WHERE disorder_code = ?
            ''', (
                updated_data.get("disorder_name"),
                updated_data.get("category"),
                updated_data.get("criteria_text"),
                json.dumps(updated_data.get("keywords", []), ensure_ascii=False),
                json.dumps(updated_data.get("severity_levels", []), ensure_ascii=False),
                json.dumps(updated_data.get("risk_indicators", []), ensure_ascii=False),
                disorder_code
            ))
            conn.commit()
            
            # تسجيل التحديث
            self.log_system_update("dsm_update", f"تم تحديث معايير {disorder_code}")
            logger.info(f"تم تحديث معايير DSM للاضطراب: {disorder_code}")
        except Exception as e:
            logger.error(f"خطأ في تحديث معايير DSM: {e}")
        finally:
            conn.close()
    
    def log_system_update(self, update_type: str, description: str, version: str = None):
        """تسجيل تحديث النظام"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO system_updates (update_type, update_description, version)
                VALUES (?, ?, ?)
            ''', (update_type, description, version or self.current_dsm_version))
            conn.commit()
        except Exception as e:
            logger.error(f"خطأ في تسجيل تحديث النظام: {e}")
        finally:
            conn.close()
    
    def get_system_updates(self, limit: int = 50) -> List[Dict]:
        """الحصول على سجل تحديثات النظام"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM system_updates 
            ORDER BY update_date DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        updates = []
        for row in rows:
            update = {
                "id": row[0],
                "update_type": row[1],
                "description": row[2],
                "version": row[3],
                "date": row[4],
                "status": row[5]
            }
            updates.append(update)
        
        return updates
    
    def check_for_updates(self) -> bool:
        """فحص وجود تحديثات جديدة"""
        # في التطبيق الحقيقي، سيتم الاتصال بخدمات خارجية
        # للحصول على أحدث إصدارات DSM والمصادر العلمية
        
        try:
            # محاكاة فحص التحديثات
            last_update = self.get_last_update_date()
            current_time = datetime.now()
            
            # فحص التحديثات كل أسبوع
            if (current_time - last_update).days >= 7:
                logger.info("يتوفر تحديث جديد للنظام")
                return True
            
            return False
        except Exception as e:
            logger.error(f"خطأ في فحص التحديثات: {e}")
            return False
    
    def get_last_update_date(self) -> datetime:
        """الحصول على تاريخ آخر تحديث"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT MAX(update_date) FROM system_updates
        ''')
        
        result = cursor.fetchone()[0]
        conn.close()
        
        if result:
            return datetime.fromisoformat(result)
        else:
            return datetime.now() - timedelta(days=30)  # افتراض آخر تحديث قبل شهر
    
    def export_dsm_data(self, file_path: str):
        """تصدير بيانات DSM إلى ملف JSON"""
        criteria = self.get_dsm_criteria()
        
        export_data = {
            "version": self.current_dsm_version,
            "export_date": datetime.now().isoformat(),
            "criteria_count": len(criteria),
            "criteria": []
        }
        
        for criterion in criteria:
            export_data["criteria"].append({
                "disorder_code": criterion.disorder_code,
                "disorder_name": criterion.disorder_name,
                "category": criterion.category,
                "criteria_text": criterion.criteria_text,
                "keywords": criterion.keywords,
                "severity_levels": criterion.severity_levels,
                "risk_indicators": criterion.risk_indicators,
                "version": criterion.version
            })
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"تم تصدير بيانات DSM إلى: {file_path}")
    
    def get_statistics(self) -> Dict:
        """الحصول على إحصائيات النظام"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # عدد معايير DSM
        cursor.execute('SELECT COUNT(*) FROM dsm_criteria')
        criteria_count = cursor.fetchone()[0]
        
        # عدد الفئات
        cursor.execute('SELECT COUNT(DISTINCT category) FROM dsm_criteria')
        categories_count = cursor.fetchone()[0]
        
        # عدد المصادر العلمية
        cursor.execute('SELECT COUNT(*) FROM scientific_sources')
        sources_count = cursor.fetchone()[0]
        
        # عدد التحديثات
        cursor.execute('SELECT COUNT(*) FROM system_updates')
        updates_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "dsm_criteria_count": criteria_count,
            "categories_count": categories_count,
            "scientific_sources_count": sources_count,
            "system_updates_count": updates_count,
            "current_version": self.current_dsm_version,
            "last_update": self.get_last_update_date().isoformat()
        }

# مثال على الاستخدام
if __name__ == "__main__":
    # إنشاء خدمة إدارة DSM
    dsm_service = DSMManagementService()
    
    # تحليل نص مريض تجريبي
    patient_text = "أشعر بالقلق الشديد كل يوم ولا أستطيع النوم جيداً. أشعر بالتعب المستمر وصعوبة في التركيز في العمل."
    
    analysis = dsm_service.analyze_patient_text(patient_text)
    
    print("تحليل حالة المريض:")
    print(f"الكلمات المفتاحية: {analysis['extracted_keywords']}")
    print(f"مستوى المخاطر: {analysis['risk_level']}")
    print(f"درجة الثقة: {analysis['confidence_score']:.2f}")
    
    print("\nالاضطرابات المحتملة:")
    for disorder in analysis['potential_disorders']:
        print(f"- {disorder['disorder_name']} ({disorder['disorder_code']})")
        print(f"  الثقة: {disorder['confidence']:.2f}")
        print(f"  الأعراض المطابقة: {disorder['matching_symptoms']}")
    
    print("\nالتوصيات:")
    for recommendation in analysis['recommendations']:
        print(f"- {recommendation}")
    
    # عرض إحصائيات النظام
    stats = dsm_service.get_statistics()
    print(f"\nإحصائيات النظام:")
    print(f"عدد معايير DSM: {stats['dsm_criteria_count']}")
    print(f"عدد الفئات: {stats['categories_count']}")
    print(f"الإصدار الحالي: {stats['current_version']}")
