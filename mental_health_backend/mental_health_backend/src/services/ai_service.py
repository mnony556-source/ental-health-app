import openai
import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import os

class AITherapyService:
    """
    خدمة الذكاء الاصطناعي للمحادثة العلاجية وتحليل الحالات النفسية
    """
    
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.conversation_history = []
        self.patient_info = {}
        
        # نماذج الأسئلة العلاجية المهيكلة
        self.therapy_questions = [
            "مرحباً! أنا هنا لمساعدتك. ما اسمك من فضلك؟",
            "كم عمرك؟",
            "ما الذي يجعلك تبحث عن المساعدة اليوم؟",
            "متى بدأت تشعر بهذه الطريقة؟",
            "كيف تؤثر هذه المشاعر على حياتك اليومية؟",
            "هل لديك أي أفكار تؤذي نفسك أو الآخرين؟",
            "كيف تتعامل عادة مع التوتر؟",
            "هل تتناول أي أدوية حالياً؟",
            "كيف هي علاقاتك مع الأصدقاء والعائلة؟",
            "ما هي أهدافك للعلاج؟"
        ]
        
        self.current_question_index = 0
        
    def start_conversation(self, session_code: str) -> str:
        """بدء محادثة جديدة"""
        self.conversation_history = []
        self.patient_info = {'session_code': session_code}
        self.current_question_index = 0
        
        welcome_message = self.therapy_questions[0]
        self.conversation_history.append({
            'role': 'assistant',
            'content': welcome_message,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return welcome_message
    
    def process_patient_response(self, user_message: str) -> str:
        """معالجة رد المريض وتوليد الاستجابة التالية"""
        
        # حفظ رد المريض
        self.conversation_history.append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # استخراج المعلومات الأساسية
        self._extract_patient_info(user_message)
        
        # تحليل المخاطر الفورية
        risk_level = self._assess_immediate_risk(user_message)
        if risk_level == 'high':
            crisis_response = self._handle_crisis_situation()
            self.conversation_history.append({
                'role': 'assistant',
                'content': crisis_response,
                'timestamp': datetime.utcnow().isoformat(),
                'type': 'crisis_intervention'
            })
            return crisis_response
        
        # توليد الاستجابة التالية
        next_response = self._generate_therapeutic_response(user_message)
        
        self.conversation_history.append({
            'role': 'assistant',
            'content': next_response,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return next_response
    
    def _extract_patient_info(self, message: str):
        """استخراج المعلومات الأساسية من رد المريض"""
        
        if self.current_question_index == 0:  # السؤال عن الاسم
            # استخراج الاسم من الرد
            name_patterns = [
                r'اسمي\s+(\w+)',
                r'أنا\s+(\w+)',
                r'(\w+)\s+اسمي',
                r'اسم\w*\s+(\w+)'
            ]
            for pattern in name_patterns:
                match = re.search(pattern, message)
                if match:
                    self.patient_info['name'] = match.group(1)
                    break
        
        elif self.current_question_index == 1:  # السؤال عن العمر
            # استخراج العمر
            age_patterns = [
                r'عمري\s+(\d+)',
                r'(\d+)\s+سنة',
                r'عندي\s+(\d+)',
                r'أبلغ\s+(\d+)'
            ]
            for pattern in age_patterns:
                match = re.search(pattern, message)
                if match:
                    self.patient_info['age'] = int(match.group(1))
                    break
    
    def _assess_immediate_risk(self, message: str) -> str:
        """تقييم المخاطر الفورية في رسالة المريض"""
        
        high_risk_keywords = [
            'أريد أن أموت', 'أفكر في الانتحار', 'سأؤذي نفسي', 'لا أريد أن أعيش',
            'سأقتل نفسي', 'أريد أن أنهي حياتي', 'لا يوجد أمل', 'الموت أفضل',
            'سأؤذي الآخرين', 'أريد أن أقتل', 'سأنتقم'
        ]
        
        medium_risk_keywords = [
            'أشعر بالاكتئاب الشديد', 'لا أستطيع التحمل', 'أشعر باليأس',
            'لا أرى مخرجاً', 'أشعر بالوحدة الشديدة', 'كل شيء بلا معنى'
        ]
        
        message_lower = message.lower()
        
        for keyword in high_risk_keywords:
            if keyword in message_lower:
                return 'high'
        
        for keyword in medium_risk_keywords:
            if keyword in message_lower:
                return 'medium'
        
        return 'low'
    
    def _handle_crisis_situation(self) -> str:
        """التعامل مع حالات الأزمة"""
        crisis_response = """
        أفهم أنك تمر بوقت صعب جداً. سلامتك مهمة جداً بالنسبة لي.
        
        إذا كنت في خطر فوري، يرجى الاتصال بـ:
        - خط المساعدة النفسية: 920033360
        - الطوارئ: 999
        
        هل يمكنك أن تخبرني إذا كنت في مكان آمن الآن؟
        هل هناك شخص تثق به يمكنه أن يكون معك؟
        """
        
        return crisis_response.strip()
    
    def _generate_therapeutic_response(self, user_message: str) -> str:
        """توليد استجابة علاجية مناسبة"""
        
        # إذا كان لدينا أسئلة مهيكلة متبقية
        if self.current_question_index < len(self.therapy_questions) - 1:
            self.current_question_index += 1
            
            # إضافة استجابة تعاطفية قبل السؤال التالي
            empathetic_responses = [
                "شكراً لك على مشاركة هذا معي. ",
                "أقدر صراحتك. ",
                "أفهم ما تقوله. ",
                "هذا مهم جداً. "
            ]
            
            import random
            empathy = random.choice(empathetic_responses)
            next_question = self.therapy_questions[self.current_question_index]
            
            return empathy + next_question
        
        # إذا انتهت الأسئلة المهيكلة، استخدم الذكاء الاصطناعي
        return self._generate_ai_response(user_message)
    
    def _generate_ai_response(self, user_message: str) -> str:
        """توليد استجابة باستخدام الذكاء الاصطناعي"""
        
        system_prompt = """
        أنت معالج نفسي ذكي ومتخصص. مهمتك هي:
        1. الاستماع بتعاطف وفهم للمريض
        2. طرح أسئلة مفيدة لفهم حالته بشكل أفضل
        3. تقديم الدعم النفسي المناسب
        4. تجنب التشخيص المباشر أو وصف الأدوية
        5. التحدث باللغة العربية بطريقة دافئة ومهنية
        
        تذكر: أنت تجري تقييماً أولياً فقط، وليس علاجاً كاملاً.
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            # استجابة احتياطية في حالة فشل الذكاء الاصطناعي
            fallback_responses = [
                "أفهم ما تشعر به. هل يمكنك أن تخبرني أكثر عن ذلك؟",
                "شكراً لك على مشاركة هذا معي. كيف تؤثر هذه المشاعر على حياتك اليومية؟",
                "أقدر ثقتك بي. ما الذي تشعر أنه سيساعدك أكثر الآن؟"
            ]
            
            import random
            return random.choice(fallback_responses)
    
    def analyze_session_with_dsm(self) -> Dict:
        """تحليل الجلسة وتقديم انطباعات أولية بناءً على معايير DSM"""
        
        if not self.conversation_history:
            return {'error': 'لا توجد محادثة للتحليل'}
        
        # جمع كل المحادثة في نص واحد
        full_conversation = ""
        for message in self.conversation_history:
            if message['role'] == 'user':
                full_conversation += f"المريض: {message['content']}\n"
            else:
                full_conversation += f"المعالج: {message['content']}\n"
        
        # تحليل باستخدام الذكاء الاصطناعي
        analysis_prompt = f"""
        بناءً على المحادثة التالية مع مريض، قدم تحليلاً أولياً يتضمن:
        
        1. الانطباعات الأولية
        2. الأعراض المحتملة
        3. التصنيف المحتمل حسب DSM-5 (إن وجد)
        4. مستوى المخاطر (منخفض/متوسط/عالي)
        5. التوصيات للمعالج
        
        المحادثة:
        {full_conversation}
        
        يرجى تقديم التحليل بصيغة JSON مع المفاتيح التالية:
        - initial_impressions
        - symptoms
        - dsm_classification
        - risk_level
        - recommendations
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "أنت خبير في علم النفس الإكلينيكي ومعايير DSM-5. قدم تحليلاً مهنياً ودقيقاً."},
                    {"role": "user", "content": analysis_prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            analysis_text = response.choices[0].message.content.strip()
            
            # محاولة استخراج JSON من الاستجابة
            try:
                # البحث عن JSON في النص
                json_match = re.search(r'\{.*\}', analysis_text, re.DOTALL)
                if json_match:
                    analysis_json = json.loads(json_match.group())
                else:
                    # إذا لم يكن JSON، إنشاء هيكل افتراضي
                    analysis_json = {
                        'initial_impressions': analysis_text,
                        'symptoms': 'يتطلب تقييم إضافي',
                        'dsm_classification': 'غير محدد',
                        'risk_level': 'متوسط',
                        'recommendations': 'يُنصح بمتابعة مع معالج مختص'
                    }
                
            except json.JSONDecodeError:
                analysis_json = {
                    'initial_impressions': analysis_text,
                    'symptoms': 'يتطلب تقييم إضافي',
                    'dsm_classification': 'غير محدد',
                    'risk_level': 'متوسط',
                    'recommendations': 'يُنصح بمتابعة مع معالج مختص'
                }
            
            # إضافة معلومات إضافية
            analysis_json.update({
                'patient_info': self.patient_info,
                'session_duration': len(self.conversation_history),
                'analysis_timestamp': datetime.utcnow().isoformat()
            })
            
            return analysis_json
            
        except Exception as e:
            return {
                'error': f'فشل في التحليل: {str(e)}',
                'initial_impressions': 'تعذر إجراء التحليل التلقائي',
                'dsm_classification': 'غير محدد',
                'risk_level': 'متوسط',
                'recommendations': 'يُنصح بمراجعة المحادثة يدوياً'
            }
    
    def get_conversation_transcript(self) -> str:
        """الحصول على نسخة نصية كاملة من المحادثة"""
        transcript = ""
        for message in self.conversation_history:
            role = "المريض" if message['role'] == 'user' else "المساعد الذكي"
            timestamp = message.get('timestamp', '')
            transcript += f"[{timestamp}] {role}: {message['content']}\n\n"
        
        return transcript
    
    def end_session(self) -> Dict:
        """إنهاء الجلسة وتقديم التحليل النهائي"""
        
        final_analysis = self.analyze_session_with_dsm()
        transcript = self.get_conversation_transcript()
        
        return {
            'analysis': final_analysis,
            'transcript': transcript,
            'patient_info': self.patient_info,
            'session_summary': {
                'total_messages': len(self.conversation_history),
                'session_duration_minutes': len(self.conversation_history) * 2,  # تقدير تقريبي
                'completed_at': datetime.utcnow().isoformat()
            }
        }
