import { useState } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Textarea } from '@/components/ui/textarea.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { Brain, Users, MessageCircle, Shield, Video, FileText, Plus, Eye, Clock, AlertTriangle } from 'lucide-react'
import './App.css'

function App() {
  const [currentView, setCurrentView] = useState('home') // home, therapist-login, therapist-dashboard, patient-session
  const [sessionCode, setSessionCode] = useState('')
  const [therapistData, setTherapistData] = useState(null)
  const [chatMessages, setChatMessages] = useState([])
  const [currentMessage, setCurrentMessage] = useState('')
  const [isSessionActive, setIsSessionActive] = useState(false)

  // Mock data for demonstration
  const mockSessions = [
    {
      id: '1',
      sessionCode: 'MH-2024-1002-001',
      patientName: 'أحمد محمد',
      patientAge: 28,
      status: 'completed',
      riskLevel: 'متوسط',
      dsmClassification: 'F41.1 - اضطراب القلق العام',
      createdAt: '2024-10-02T10:30:00Z',
      completedAt: '2024-10-02T11:15:00Z'
    },
    {
      id: '2',
      sessionCode: 'MH-2024-1002-002',
      patientName: 'فاطمة أحمد',
      patientAge: 35,
      status: 'completed',
      riskLevel: 'منخفض',
      dsmClassification: 'Z73.0 - إرهاق مهني',
      createdAt: '2024-10-02T14:20:00Z',
      completedAt: '2024-10-02T15:00:00Z'
    }
  ]

  const handleTherapistLogin = (email, password) => {
    // Mock login - في التطبيق الحقيقي سيتم الاتصال بـ API
    setTherapistData({
      id: '1',
      fullName: 'د. سارة الأحمد',
      email: email,
      workplace: 'مستشفى الملك فيصل التخصصي',
      verificationStatus: 'approved'
    })
    setCurrentView('therapist-dashboard')
  }

  const handleStartPatientSession = async () => {
    if (!sessionCode.trim()) return
    
    // Mock session start - في التطبيق الحقيقي سيتم الاتصال بـ API
    setIsSessionActive(true)
    setChatMessages([
      {
        role: 'assistant',
        content: 'مرحباً! أنا هنا لمساعدتك. ما اسمك من فضلك؟',
        timestamp: new Date().toISOString()
      }
    ])
    setCurrentView('patient-session')
  }

  const handleSendMessage = async () => {
    if (!currentMessage.trim()) return

    const userMessage = {
      role: 'user',
      content: currentMessage,
      timestamp: new Date().toISOString()
    }

    setChatMessages(prev => [...prev, userMessage])
    setCurrentMessage('')

    // Mock AI response - في التطبيق الحقيقي سيتم الاتصال بـ API
    setTimeout(() => {
      const aiResponse = {
        role: 'assistant',
        content: 'شكراً لك على مشاركة هذا معي. هل يمكنك أن تخبرني أكثر عن ما تشعر به؟',
        timestamp: new Date().toISOString()
      }
      setChatMessages(prev => [...prev, aiResponse])
    }, 1000)
  }

  const createNewSession = () => {
    // Mock session creation - في التطبيق الحقيقي سيتم الاتصال بـ API
    const newCode = `MH-2024-${String(Date.now()).slice(-6)}`
    alert(`تم إنشاء جلسة جديدة بنجاح!\n\nكود الجلسة: ${newCode}\n\nيرجى إعطاء هذا الكود للمريض`)
  }

  const getRiskLevelColor = (level) => {
    switch (level) {
      case 'عالي': return 'bg-red-100 text-red-800 border-red-200'
      case 'متوسط': return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'منخفض': return 'bg-green-100 text-green-800 border-green-200'
      default: return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  // Home Page
  if (currentView === 'home') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
        {/* Header */}
        <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200 sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-4">
              <div className="flex items-center space-x-3 rtl:space-x-reverse">
                <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-2 rounded-lg">
                  <Brain className="h-8 w-8 text-white" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">تطبيق الصحة النفسية</h1>
                  <p className="text-sm text-gray-600">مدعوم بالذكاء الاصطناعي</p>
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* Hero Section */}
        <section className="py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <div className="max-w-3xl mx-auto">
              <h2 className="text-5xl font-bold text-gray-900 mb-6">
                مساعد ذكي للصحة النفسية
              </h2>
              <p className="text-xl text-gray-600 mb-8">
                روبوت محادثة متقدم يساعد المعالجين في إجراء تقييمات أولية للمرضى 
                باستخدام أحدث تقنيات الذكاء الاصطناعي ومعايير DSM
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
                <Button 
                  size="lg" 
                  className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white px-8 py-3 text-lg"
                  onClick={() => setCurrentView('therapist-login')}
                >
                  <Users className="mr-2 h-5 w-5" />
                  أنا معالج نفسي
                </Button>
                
                <Button 
                  size="lg" 
                  variant="outline" 
                  className="border-2 border-gray-300 hover:border-blue-500 px-8 py-3 text-lg"
                  onClick={() => setCurrentView('patient-code')}
                >
                  <MessageCircle className="mr-2 h-5 w-5" />
                  أحتاج للاستشارة
                </Button>
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="py-16 bg-white/50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-12">
              <h3 className="text-3xl font-bold text-gray-900 mb-4">الميزات الرئيسية</h3>
              <p className="text-lg text-gray-600">تقنيات متقدمة لخدمة أفضل</p>
            </div>
            
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              <Card className="text-center hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="bg-blue-100 p-3 rounded-full w-fit mx-auto mb-4">
                    <Brain className="h-8 w-8 text-blue-600" />
                  </div>
                  <CardTitle className="text-lg">ذكاء اصطناعي متقدم</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600">محادثة ذكية تفهم اللغة العربية بجميع لهجاتها والإنجليزية</p>
                </CardContent>
              </Card>

              <Card className="text-center hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="bg-green-100 p-3 rounded-full w-fit mx-auto mb-4">
                    <Shield className="h-8 w-8 text-green-600" />
                  </div>
                  <CardTitle className="text-lg">خصوصية وأمان</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600">حماية كاملة للبيانات مع عدم تسجيل الصوت أو الفيديو</p>
                </CardContent>
              </Card>

              <Card className="text-center hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="bg-purple-100 p-3 rounded-full w-fit mx-auto mb-4">
                    <FileText className="h-8 w-8 text-purple-600" />
                  </div>
                  <CardTitle className="text-lg">تحليل DSM</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600">تحليل دقيق للحالات بناءً على أحدث معايير DSM-5-TR</p>
                </CardContent>
              </Card>

              <Card className="text-center hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="bg-orange-100 p-3 rounded-full w-fit mx-auto mb-4">
                    <Video className="h-8 w-8 text-orange-600" />
                  </div>
                  <CardTitle className="text-lg">مكالمات فيديو</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600">تفاعل مرئي مباشر مع الروبوت الذكي</p>
                </CardContent>
              </Card>
            </div>
          </div>
        </section>
      </div>
    )
  }

  // Therapist Login
  if (currentView === 'therapist-login') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-3 rounded-full w-fit mx-auto mb-4">
              <Users className="h-8 w-8 text-white" />
            </div>
            <CardTitle className="text-2xl">تسجيل دخول المعالج</CardTitle>
            <CardDescription>أدخل بياناتك للوصول إلى لوحة التحكم</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email">البريد الإلكتروني</Label>
              <Input id="email" type="email" placeholder="doctor@example.com" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">كلمة المرور</Label>
              <Input id="password" type="password" />
            </div>
            <div className="flex gap-2">
              <Button 
                className="flex-1 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                onClick={() => handleTherapistLogin('doctor@example.com', 'password')}
              >
                تسجيل الدخول
              </Button>
              <Button 
                variant="outline" 
                onClick={() => setCurrentView('home')}
              >
                رجوع
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  // Patient Code Entry
  if (currentView === 'patient-code') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <div className="bg-gradient-to-r from-green-500 to-blue-500 p-3 rounded-full w-fit mx-auto mb-4">
              <MessageCircle className="h-8 w-8 text-white" />
            </div>
            <CardTitle className="text-2xl">بدء الجلسة</CardTitle>
            <CardDescription>أدخل الكود الذي حصلت عليه من المعالج</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="sessionCode">كود الجلسة</Label>
              <Input 
                id="sessionCode" 
                placeholder="MH-2024-1002-001"
                value={sessionCode}
                onChange={(e) => setSessionCode(e.target.value)}
              />
            </div>
            <div className="flex gap-2">
              <Button 
                className="flex-1 bg-gradient-to-r from-green-500 to-blue-500 hover:from-green-600 hover:to-blue-600"
                onClick={handleStartPatientSession}
                disabled={!sessionCode.trim()}
              >
                <Video className="mr-2 h-4 w-4" />
                بدء الجلسة
              </Button>
              <Button 
                variant="outline" 
                onClick={() => setCurrentView('home')}
              >
                رجوع
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  // Therapist Dashboard
  if (currentView === 'therapist-dashboard') {
    return (
      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white shadow-sm border-b">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-4">
              <div className="flex items-center space-x-3 rtl:space-x-reverse">
                <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-2 rounded-lg">
                  <Brain className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h1 className="text-xl font-semibold text-gray-900">لوحة تحكم المعالج</h1>
                  <p className="text-sm text-gray-600">مرحباً، {therapistData?.fullName}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Button onClick={createNewSession} className="bg-green-600 hover:bg-green-700">
                  <Plus className="mr-2 h-4 w-4" />
                  إضافة مريض جديد
                </Button>
                <Button variant="outline" onClick={() => setCurrentView('home')}>
                  تسجيل الخروج
                </Button>
              </div>
            </div>
          </div>
        </header>

        {/* Dashboard Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Tabs defaultValue="sessions" className="space-y-6">
            <TabsList className="grid w-full grid-cols-2">
              <TabsTrigger value="sessions">الجلسات</TabsTrigger>
              <TabsTrigger value="analytics">الإحصائيات</TabsTrigger>
            </TabsList>

            <TabsContent value="sessions" className="space-y-6">
              <div className="grid gap-6">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <FileText className="h-5 w-5" />
                      الجلسات الحديثة
                    </CardTitle>
                    <CardDescription>جلسات المرضى وتحليلاتها</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {mockSessions.map((session) => (
                        <div key={session.id} className="border rounded-lg p-4 hover:bg-gray-50 transition-colors">
                          <div className="flex justify-between items-start mb-3">
                            <div>
                              <h3 className="font-semibold text-lg">{session.patientName}</h3>
                              <p className="text-sm text-gray-600">العمر: {session.patientAge} سنة</p>
                              <p className="text-sm text-gray-600">كود الجلسة: {session.sessionCode}</p>
                            </div>
                            <div className="flex flex-col items-end gap-2">
                              <Badge className={getRiskLevelColor(session.riskLevel)}>
                                مستوى المخاطر: {session.riskLevel}
                              </Badge>
                              <div className="flex items-center text-sm text-gray-500">
                                <Clock className="h-4 w-4 mr-1" />
                                {new Date(session.completedAt).toLocaleDateString('ar-SA')}
                              </div>
                            </div>
                          </div>
                          
                          <div className="bg-blue-50 p-3 rounded-md mb-3">
                            <p className="text-sm font-medium text-blue-900 mb-1">التصنيف التشخيصي:</p>
                            <p className="text-sm text-blue-800">{session.dsmClassification}</p>
                          </div>
                          
                          <div className="flex justify-end">
                            <Button variant="outline" size="sm">
                              <Eye className="mr-2 h-4 w-4" />
                              عرض التفاصيل
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            <TabsContent value="analytics" className="space-y-6">
              <div className="grid md:grid-cols-3 gap-6">
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium text-gray-600">إجمالي الجلسات</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">24</div>
                    <p className="text-xs text-gray-500">+12% من الشهر الماضي</p>
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium text-gray-600">المرضى النشطون</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">18</div>
                    <p className="text-xs text-gray-500">+8% من الشهر الماضي</p>
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium text-gray-600">حالات عالية المخاطر</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold text-red-600">3</div>
                    <p className="text-xs text-gray-500">تحتاج متابعة فورية</p>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>
          </Tabs>
        </main>
      </div>
    )
  }

  // Patient Session
  if (currentView === 'patient-session') {
    return (
      <div className="h-screen bg-gradient-to-br from-blue-50 via-white to-green-50 flex flex-col">
        {/* Header */}
        <header className="bg-white/90 backdrop-blur-sm border-b border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3 rtl:space-x-reverse">
              <div className="bg-gradient-to-r from-green-500 to-blue-500 p-2 rounded-full">
                <MessageCircle className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-lg font-semibold text-gray-900">جلسة الاستشارة</h1>
                <p className="text-sm text-gray-600">كود الجلسة: {sessionCode}</p>
              </div>
            </div>
            <Button variant="destructive" onClick={() => setCurrentView('home')}>
              إنهاء الجلسة
            </Button>
          </div>
        </header>

        {/* Chat Area */}
        <div className="flex-1 flex flex-col max-w-4xl mx-auto w-full p-4">
          <div className="flex-1 bg-white rounded-lg shadow-sm border overflow-hidden flex flex-col">
            {/* Messages */}
            <div className="flex-1 p-4 overflow-y-auto space-y-4">
              {chatMessages.map((message, index) => (
                <div key={index} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                    message.role === 'user' 
                      ? 'bg-blue-500 text-white' 
                      : 'bg-gray-100 text-gray-900'
                  }`}>
                    <p className="text-sm">{message.content}</p>
                    <p className="text-xs opacity-70 mt-1">
                      {new Date(message.timestamp).toLocaleTimeString('ar-SA')}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            {/* Input Area */}
            <div className="border-t p-4">
              <div className="flex gap-2">
                <Input
                  placeholder="اكتب رسالتك هنا..."
                  value={currentMessage}
                  onChange={(e) => setCurrentMessage(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                  className="flex-1"
                />
                <Button onClick={handleSendMessage} disabled={!currentMessage.trim()}>
                  إرسال
                </Button>
              </div>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return null
}

export default App
