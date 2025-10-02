from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import uuid
import secrets
import string
from datetime import datetime

from src.models.therapist import db, Therapist, Session
from src.services.ai_service import AITherapyService

therapist_bp = Blueprint('therapist', __name__)

# خدمة الذكاء الاصطناعي العامة
ai_sessions = {}  # تخزين مؤقت للجلسات النشطة

def generate_session_code():
    """توليد كود جلسة فريد"""
    prefix = "MH"
    year = datetime.now().year
    month = datetime.now().month
    day = datetime.now().day
    random_part = ''.join(secrets.choice(string.digits) for _ in range(3))
    
    return f"{prefix}-{year}-{month:02d}{day:02d}-{random_part}"

@therapist_bp.route('/register', methods=['POST'])
def register_therapist():
    """تسجيل معالج جديد"""
    try:
        data = request.get_json()
        
        # التحقق من البيانات المطلوبة
        required_fields = ['email', 'password', 'full_name', 'phone', 'workplace', 'address']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'الحقل {field} مطلوب'}), 400
        
        # التحقق من عدم وجود المعالج مسبقاً
        existing_therapist = Therapist.query.filter_by(email=data['email']).first()
        if existing_therapist:
            return jsonify({'error': 'البريد الإلكتروني مستخدم مسبقاً'}), 400
        
        # إنشاء معالج جديد
        therapist = Therapist(
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            full_name=data['full_name'],
            phone=data['phone'],
            workplace=data['workplace'],
            address=data['address']
        )
        
        db.session.add(therapist)
        db.session.commit()
        
        return jsonify({
            'message': 'تم التسجيل بنجاح',
            'therapist': therapist.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'خطأ في التسجيل: {str(e)}'}), 500

@therapist_bp.route('/login', methods=['POST'])
def login_therapist():
    """تسجيل دخول المعالج"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'البريد الإلكتروني وكلمة المرور مطلوبان'}), 400
        
        therapist = Therapist.query.filter_by(email=data['email']).first()
        
        if not therapist or not check_password_hash(therapist.password_hash, data['password']):
            return jsonify({'error': 'بيانات تسجيل الدخول غير صحيحة'}), 401
        
        if therapist.verification_status != 'approved':
            return jsonify({
                'error': 'حسابك قيد المراجعة. يرجى انتظار الموافقة.',
                'verification_status': therapist.verification_status
            }), 403
        
        return jsonify({
            'message': 'تم تسجيل الدخول بنجاح',
            'therapist': therapist.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'خطأ في تسجيل الدخول: {str(e)}'}), 500

@therapist_bp.route('/upload-documents', methods=['POST'])
def upload_documents():
    """رفع المستندات للتحقق"""
    try:
        therapist_id = request.form.get('therapist_id')
        if not therapist_id:
            return jsonify({'error': 'معرف المعالج مطلوب'}), 400
        
        therapist = Therapist.query.get(therapist_id)
        if not therapist:
            return jsonify({'error': 'المعالج غير موجود'}), 404
        
        # إنشاء مجلد للمستندات
        upload_folder = os.path.join('uploads', 'documents', therapist_id)
        os.makedirs(upload_folder, exist_ok=True)
        
        # رفع الشهادة الجامعية
        if 'university_certificate' in request.files:
            file = request.files['university_certificate']
            if file.filename:
                filename = secure_filename(f"certificate_{therapist_id}_{file.filename}")
                file_path = os.path.join(upload_folder, filename)
                file.save(file_path)
                therapist.university_certificate = file_path
        
        # رفع البطاقة الشخصية
        if 'national_id' in request.files:
            file = request.files['national_id']
            if file.filename:
                filename = secure_filename(f"national_id_{therapist_id}_{file.filename}")
                file_path = os.path.join(upload_folder, filename)
                file.save(file_path)
                therapist.national_id = file_path
        
        # تحديث حالة التحقق
        therapist.verification_status = 'under_review'
        db.session.commit()
        
        return jsonify({
            'message': 'تم رفع المستندات بنجاح. سيتم مراجعتها قريباً.',
            'verification_status': therapist.verification_status
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'خطأ في رفع المستندات: {str(e)}'}), 500

@therapist_bp.route('/<therapist_id>/sessions', methods=['GET'])
def get_therapist_sessions(therapist_id):
    """الحصول على جلسات المعالج"""
    try:
        therapist = Therapist.query.get(therapist_id)
        if not therapist:
            return jsonify({'error': 'المعالج غير موجود'}), 404
        
        sessions = Session.query.filter_by(therapist_id=therapist_id).order_by(Session.created_at.desc()).all()
        
        return jsonify({
            'sessions': [session.to_dict() for session in sessions]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'خطأ في جلب الجلسات: {str(e)}'}), 500

@therapist_bp.route('/<therapist_id>/create-session', methods=['POST'])
def create_session(therapist_id):
    """إنشاء جلسة جديدة للمريض"""
    try:
        therapist = Therapist.query.get(therapist_id)
        if not therapist:
            return jsonify({'error': 'المعالج غير موجود'}), 404
        
        # توليد كود جلسة فريد
        session_code = generate_session_code()
        
        # التأكد من عدم تكرار الكود
        while Session.query.filter_by(session_code=session_code).first():
            session_code = generate_session_code()
        
        # إنشاء جلسة جديدة
        session = Session(
            session_code=session_code,
            therapist_id=therapist_id
        )
        
        db.session.add(session)
        db.session.commit()
        
        return jsonify({
            'message': 'تم إنشاء الجلسة بنجاح',
            'session': session.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'خطأ في إنشاء الجلسة: {str(e)}'}), 500

@therapist_bp.route('/session/<session_code>/start', methods=['POST'])
def start_patient_session(session_code):
    """بدء جلسة المريض"""
    try:
        session = Session.query.filter_by(session_code=session_code).first()
        if not session:
            return jsonify({'error': 'كود الجلسة غير صحيح'}), 404
        
        if session.session_status != 'active':
            return jsonify({'error': 'الجلسة غير نشطة'}), 400
        
        # إنشاء خدمة ذكاء اصطناعي للجلسة
        ai_service = AITherapyService()
        welcome_message = ai_service.start_conversation(session_code)
        
        # حفظ الخدمة في التخزين المؤقت
        ai_sessions[session_code] = ai_service
        
        return jsonify({
            'message': 'تم بدء الجلسة بنجاح',
            'welcome_message': welcome_message,
            'session_id': session.id
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'خطأ في بدء الجلسة: {str(e)}'}), 500

@therapist_bp.route('/session/<session_code>/chat', methods=['POST'])
def chat_with_ai(session_code):
    """المحادثة مع الذكاء الاصطناعي"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'الرسالة مطلوبة'}), 400
        
        # التحقق من وجود الجلسة
        session = Session.query.filter_by(session_code=session_code).first()
        if not session:
            return jsonify({'error': 'كود الجلسة غير صحيح'}), 404
        
        # الحصول على خدمة الذكاء الاصطناعي
        ai_service = ai_sessions.get(session_code)
        if not ai_service:
            return jsonify({'error': 'الجلسة غير نشطة. يرجى بدء الجلسة أولاً.'}), 400
        
        # معالجة رسالة المريض
        ai_response = ai_service.process_patient_response(user_message)
        
        return jsonify({
            'response': ai_response,
            'session_active': True
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'خطأ في المحادثة: {str(e)}'}), 500

@therapist_bp.route('/session/<session_code>/end', methods=['POST'])
def end_patient_session(session_code):
    """إنهاء جلسة المريض وتحليل النتائج"""
    try:
        session = Session.query.filter_by(session_code=session_code).first()
        if not session:
            return jsonify({'error': 'كود الجلسة غير صحيح'}), 404
        
        # الحصول على خدمة الذكاء الاصطناعي
        ai_service = ai_sessions.get(session_code)
        if not ai_service:
            return jsonify({'error': 'لا توجد جلسة نشطة للتحليل'}), 400
        
        # إنهاء الجلسة وتحليل النتائج
        session_results = ai_service.end_session()
        
        # حفظ النتائج في قاعدة البيانات
        session.conversation_transcript = session_results['transcript']
        session.session_status = 'completed'
        session.completed_at = datetime.utcnow()
        
        # حفظ معلومات المريض
        patient_info = session_results.get('patient_info', {})
        if patient_info.get('name'):
            session.patient_name = patient_info['name']
        if patient_info.get('age'):
            session.patient_age = patient_info['age']
        
        # حفظ تحليل الذكاء الاصطناعي
        analysis = session_results.get('analysis', {})
        if not analysis.get('error'):
            session.initial_impressions = analysis.get('initial_impressions', '')
            session.dsm_classification = analysis.get('dsm_classification', '')
            session.risk_level = analysis.get('risk_level', 'متوسط')
            session.recommended_actions = analysis.get('recommendations', '')
        
        db.session.commit()
        
        # إزالة الجلسة من التخزين المؤقت
        if session_code in ai_sessions:
            del ai_sessions[session_code]
        
        # إرسال إشعار للمعالج (يمكن تطويره لاحقاً)
        
        return jsonify({
            'message': 'تم إنهاء الجلسة بنجاح',
            'session_results': session_results,
            'session': session.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'خطأ في إنهاء الجلسة: {str(e)}'}), 500

@therapist_bp.route('/session/<session_id>/details', methods=['GET'])
def get_session_details(session_id):
    """الحصول على تفاصيل جلسة محددة"""
    try:
        session = Session.query.get(session_id)
        if not session:
            return jsonify({'error': 'الجلسة غير موجودة'}), 404
        
        return jsonify({
            'session': session.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'خطأ في جلب تفاصيل الجلسة: {str(e)}'}), 500
