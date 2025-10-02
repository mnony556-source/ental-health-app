"""
API endpoints لإدارة محتوى DSM والمصادر العلمية
"""

from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
import logging
from datetime import datetime
import os
import sys

# إضافة مسار المشروع لاستيراد الخدمات
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.dsm_management_service import DSMManagementService, ScientificSource

# إعداد نظام السجلات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# إنشاء Blueprint
dsm_bp = Blueprint('dsm_management', __name__, url_prefix='/api/dsm')

# إنشاء خدمة إدارة DSM
dsm_service = DSMManagementService()

@dsm_bp.route('/criteria', methods=['GET'])
@cross_origin()
def get_all_criteria():
    """الحصول على جميع معايير DSM"""
    try:
        criteria = dsm_service.get_dsm_criteria()
        
        result = []
        for criterion in criteria:
            result.append({
                "disorder_code": criterion.disorder_code,
                "disorder_name": criterion.disorder_name,
                "category": criterion.category,
                "criteria_text": criterion.criteria_text,
                "keywords": criterion.keywords,
                "version": criterion.version,
                "severity_levels": criterion.severity_levels,
                "risk_indicators": criterion.risk_indicators,
                "last_updated": criterion.last_updated.isoformat()
            })
        
        return jsonify({
            "success": True,
            "data": result,
            "count": len(result),
            "version": dsm_service.current_dsm_version
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في الحصول على معايير DSM: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في الحصول على معايير DSM",
            "details": str(e)
        }), 500

@dsm_bp.route('/criteria/<disorder_code>', methods=['GET'])
@cross_origin()
def get_criterion_by_code(disorder_code):
    """الحصول على معيار DSM محدد"""
    try:
        criteria = dsm_service.get_dsm_criteria(disorder_code)
        
        if not criteria:
            return jsonify({
                "success": False,
                "error": "لم يتم العثور على المعيار المطلوب"
            }), 404
        
        criterion = criteria[0]
        result = {
            "disorder_code": criterion.disorder_code,
            "disorder_name": criterion.disorder_name,
            "category": criterion.category,
            "criteria_text": criterion.criteria_text,
            "keywords": criterion.keywords,
            "version": criterion.version,
            "severity_levels": criterion.severity_levels,
            "risk_indicators": criterion.risk_indicators,
            "last_updated": criterion.last_updated.isoformat()
        }
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في الحصول على المعيار {disorder_code}: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في الحصول على المعيار",
            "details": str(e)
        }), 500

@dsm_bp.route('/analyze', methods=['POST'])
@cross_origin()
def analyze_patient_text():
    """تحليل نص المريض وتحديد الاضطرابات المحتملة"""
    try:
        data = request.get_json()
        
        if not data or 'patient_text' not in data:
            return jsonify({
                "success": False,
                "error": "نص المريض مطلوب"
            }), 400
        
        patient_text = data['patient_text']
        session_code = data.get('session_code', '')
        
        # تحليل النص
        analysis = dsm_service.analyze_patient_text(patient_text)
        
        # إضافة معلومات إضافية
        analysis['session_code'] = session_code
        analysis['analysis_timestamp'] = datetime.now().isoformat()
        analysis['dsm_version'] = dsm_service.current_dsm_version
        
        logger.info(f"تم تحليل نص المريض للجلسة: {session_code}")
        
        return jsonify({
            "success": True,
            "data": analysis
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في تحليل نص المريض: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في تحليل النص",
            "details": str(e)
        }), 500

@dsm_bp.route('/search', methods=['POST'])
@cross_origin()
def search_by_symptoms():
    """البحث في معايير DSM بناءً على الأعراض"""
    try:
        data = request.get_json()
        
        if not data or 'symptoms' not in data:
            return jsonify({
                "success": False,
                "error": "قائمة الأعراض مطلوبة"
            }), 400
        
        symptoms = data['symptoms']
        if not isinstance(symptoms, list):
            return jsonify({
                "success": False,
                "error": "الأعراض يجب أن تكون في شكل قائمة"
            }), 400
        
        # البحث في المعايير
        matches = dsm_service.search_dsm_by_symptoms(symptoms)
        
        result = []
        for criterion, score in matches:
            result.append({
                "disorder_code": criterion.disorder_code,
                "disorder_name": criterion.disorder_name,
                "category": criterion.category,
                "confidence_score": score,
                "matching_keywords": dsm_service.get_matching_symptoms(' '.join(symptoms), criterion.keywords),
                "severity_levels": criterion.severity_levels,
                "risk_indicators": criterion.risk_indicators
            })
        
        return jsonify({
            "success": True,
            "data": result,
            "search_symptoms": symptoms,
            "results_count": len(result)
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في البحث بالأعراض: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في البحث",
            "details": str(e)
        }), 500

@dsm_bp.route('/categories', methods=['GET'])
@cross_origin()
def get_categories():
    """الحصول على جميع فئات الاضطرابات"""
    try:
        criteria = dsm_service.get_dsm_criteria()
        categories = {}
        
        for criterion in criteria:
            category = criterion.category
            if category not in categories:
                categories[category] = {
                    "name": category,
                    "disorders": [],
                    "count": 0
                }
            
            categories[category]["disorders"].append({
                "disorder_code": criterion.disorder_code,
                "disorder_name": criterion.disorder_name
            })
            categories[category]["count"] += 1
        
        return jsonify({
            "success": True,
            "data": list(categories.values()),
            "total_categories": len(categories)
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في الحصول على الفئات: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في الحصول على الفئات",
            "details": str(e)
        }), 500

@dsm_bp.route('/statistics', methods=['GET'])
@cross_origin()
def get_statistics():
    """الحصول على إحصائيات النظام"""
    try:
        stats = dsm_service.get_statistics()
        
        return jsonify({
            "success": True,
            "data": stats
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في الحصول على الإحصائيات: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في الحصول على الإحصائيات",
            "details": str(e)
        }), 500

@dsm_bp.route('/updates', methods=['GET'])
@cross_origin()
def get_system_updates():
    """الحصول على سجل تحديثات النظام"""
    try:
        limit = request.args.get('limit', 50, type=int)
        updates = dsm_service.get_system_updates(limit)
        
        return jsonify({
            "success": True,
            "data": updates,
            "count": len(updates)
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في الحصول على التحديثات: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في الحصول على التحديثات",
            "details": str(e)
        }), 500

@dsm_bp.route('/check-updates', methods=['POST'])
@cross_origin()
def check_for_updates():
    """فحص وجود تحديثات جديدة"""
    try:
        has_updates = dsm_service.check_for_updates()
        
        return jsonify({
            "success": True,
            "data": {
                "has_updates": has_updates,
                "current_version": dsm_service.current_dsm_version,
                "last_check": datetime.now().isoformat()
            }
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في فحص التحديثات: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في فحص التحديثات",
            "details": str(e)
        }), 500

@dsm_bp.route('/criteria/<disorder_code>', methods=['PUT'])
@cross_origin()
def update_criterion(disorder_code):
    """تحديث معيار DSM"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "بيانات التحديث مطلوبة"
            }), 400
        
        # التحقق من وجود المعيار
        existing_criteria = dsm_service.get_dsm_criteria(disorder_code)
        if not existing_criteria:
            return jsonify({
                "success": False,
                "error": "المعيار غير موجود"
            }), 404
        
        # تحديث المعيار
        dsm_service.update_dsm_criteria(disorder_code, data)
        
        return jsonify({
            "success": True,
            "message": "تم تحديث المعيار بنجاح",
            "disorder_code": disorder_code
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في تحديث المعيار {disorder_code}: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في تحديث المعيار",
            "details": str(e)
        }), 500

@dsm_bp.route('/export', methods=['POST'])
@cross_origin()
def export_dsm_data():
    """تصدير بيانات DSM"""
    try:
        data = request.get_json()
        export_format = data.get('format', 'json') if data else 'json'
        
        if export_format != 'json':
            return jsonify({
                "success": False,
                "error": "تنسيق التصدير غير مدعوم"
            }), 400
        
        # تصدير البيانات
        export_path = f"/tmp/dsm_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        dsm_service.export_dsm_data(export_path)
        
        return jsonify({
            "success": True,
            "message": "تم تصدير البيانات بنجاح",
            "export_path": export_path,
            "export_time": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في تصدير البيانات: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في تصدير البيانات",
            "details": str(e)
        }), 500

@dsm_bp.route('/scientific-sources', methods=['POST'])
@cross_origin()
def add_scientific_source():
    """إضافة مصدر علمي جديد"""
    try:
        data = request.get_json()
        
        required_fields = ['source_id', 'title', 'authors', 'publication_date', 'journal']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "success": False,
                    "error": f"الحقل {field} مطلوب"
                }), 400
        
        # إنشاء مصدر علمي
        source = ScientificSource(
            source_id=data['source_id'],
            title=data['title'],
            authors=data['authors'],
            publication_date=datetime.fromisoformat(data['publication_date']),
            journal=data['journal'],
            abstract=data.get('abstract', ''),
            keywords=data.get('keywords', []),
            relevance_score=data.get('relevance_score', 0.0),
            source_url=data.get('source_url', '')
        )
        
        # إضافة المصدر
        dsm_service.add_scientific_source(source)
        
        return jsonify({
            "success": True,
            "message": "تم إضافة المصدر العلمي بنجاح",
            "source_id": source.source_id
        }), 201
        
    except Exception as e:
        logger.error(f"خطأ في إضافة المصدر العلمي: {e}")
        return jsonify({
            "success": False,
            "error": "حدث خطأ في إضافة المصدر العلمي",
            "details": str(e)
        }), 500

@dsm_bp.route('/health', methods=['GET'])
@cross_origin()
def health_check():
    """فحص صحة خدمة DSM"""
    try:
        stats = dsm_service.get_statistics()
        
        return jsonify({
            "success": True,
            "status": "healthy",
            "service": "DSM Management Service",
            "version": dsm_service.current_dsm_version,
            "criteria_count": stats['dsm_criteria_count'],
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"خطأ في فحص صحة الخدمة: {e}")
        return jsonify({
            "success": False,
            "status": "unhealthy",
            "error": str(e)
        }), 500

# معالج الأخطاء
@dsm_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "المسار غير موجود"
    }), 404

@dsm_bp.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        "success": False,
        "error": "الطريقة غير مسموحة"
    }), 405

@dsm_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "خطأ داخلي في الخادم"
    }), 500
