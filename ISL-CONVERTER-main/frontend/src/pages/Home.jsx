import React, { useState } from 'react';
import { Camera, Type, Zap, Target, Shield, Globe, ArrowRight, Video, FileText, Upload, Settings } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import ISLToText from '../components/ISLToText';
import TextToISL from '../components/TextToISL';
import VideoUpload from '../components/VideoUpload';
import CameraTest from '../components/CameraTest';
import Chatbot from '../components/Chatbot';

const Home = () => {
  const [activeTab, setActiveTab] = useState('isl-to-text');
  const [showUpload, setShowUpload] = useState(false);
  const [showCameraTest, setShowCameraTest] = useState(false);

  if (showCameraTest) {
    return <CameraTest onComplete={() => setShowCameraTest(false)} />;
  }

  if (showUpload) {
    return <VideoUpload onComplete={() => setShowUpload(false)} />;
  }

  const stats = [
    { value: '5.1M+', label: 'Deaf and Mute People in India' },
    { value: '3M+', label: 'Users of Indian Sign Language' },
    { value: '98%', label: 'Recognition Accuracy' },
  ];

  const features = [
    {
      icon: <Zap className="w-6 h-6" />,
      title: 'Real-time Translation',
      description: 'Convert Indian Sign Language to text instantly with minimal latency.',
    },
    {
      icon: <Target className="w-6 h-6" />,
      title: 'High Precision & Accuracy',
      description: 'Advanced AI algorithms ensure precise recognition and translation.',
    },
    {
      icon: <Video className="w-6 h-6" />,
      title: 'Text to ISL Conversion',
      description: 'Convert text into animated ISL sign language videos instantly.',
    },
    {
      icon: <Shield className="w-6 h-6" />,
      title: 'Secure Platform',
      description: 'Your data is protected with enterprise-grade security protocols.',
    },
    {
      icon: <FileText className="w-6 h-6" />,
      title: 'User-Friendly Interface',
      description: "Intuitive design that's easy to use for everyone, regardless of technical expertise.",
    },
    {
      icon: <Globe className="w-6 h-6" />,
      title: 'Web-Based Support',
      description: 'Access from any device with a browser, no installation required.',
    },
  ];

  const scrollToTranslator = () => {
    document.getElementById('translator-section').scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 backdrop-blur-md bg-slate-950/80 border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            Beyond
          </div>
          <div className="flex items-center gap-6">
            <a href="#home" className="text-blue-400 hover:text-blue-300 transition-colors">Home</a>
            <a href="#translator-section" className="text-slate-300 hover:text-white transition-colors">Translate</a>
            <a href="#features" className="text-slate-300 hover:text-white transition-colors">Features</a>
            <a href="#about" className="text-slate-300 hover:text-white transition-colors">About</a>
            <Button
              onClick={() => setShowCameraTest(true)}
              variant="outline"
              className="border-slate-700 text-slate-300 hover:bg-slate-800"
              size="sm"
            >
              <Settings className="w-4 h-4 mr-2" />
              Test Camera
            </Button>
            <Button
              onClick={() => setShowUpload(true)}
              className="bg-purple-600 hover:bg-purple-700 text-white"
              size="sm"
            >
              <Upload className="w-4 h-4 mr-2" />
              Upload Videos
            </Button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section id="home" className="pt-32 pb-20 px-6 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-blue-600/10 via-purple-600/10 to-transparent"></div>
        <div className="absolute top-20 left-10 w-72 h-72 bg-blue-500/20 rounded-full blur-3xl"></div>
        <div className="absolute bottom-10 right-10 w-96 h-96 bg-purple-500/20 rounded-full blur-3xl"></div>
        
        <div className="max-w-7xl mx-auto relative z-10">
          <div className="flex items-center justify-center mb-6">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-green-500/30 bg-green-500/10">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-green-400">100% Browser-Based</span>
              <span className="text-slate-400">— on-device Processing (WebGL)</span>
            </div>
          </div>

          <h1 className="text-center text-6xl font-bold mb-6 leading-tight">
            <span className="text-white">Convert </span>
            <span className="bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">Indian Sign Language</span>
            <br />
            <span className="text-white">To Text & Text To </span>
            <span className="bg-gradient-to-r from-purple-400 to-blue-500 bg-clip-text text-transparent">ISL</span>
          </h1>

          <p className="text-center text-slate-400 text-lg mb-4 max-w-3xl mx-auto">
            Trained on <span className="text-blue-400 font-semibold">41k+</span> images using{' '}
            <span className="text-purple-400 font-semibold">RTX 4060</span>, refined over{' '}
            <span className="text-blue-400 font-semibold">34+ hours</span> and counting for unmatched accuracy
          </p>

          <p className="text-center text-slate-500 italic mb-8">
            A Small Step by India, A Giant Leap in Self-Creating AI Models
          </p>

          <div className="flex items-center justify-center gap-4">
            <Button 
              onClick={scrollToTranslator}
              className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-6 text-lg rounded-lg transition-all hover:scale-105"
            >
              Get Started <ArrowRight className="ml-2 w-5 h-5" />
            </Button>
            <Button 
              variant="outline" 
              className="border-slate-700 text-slate-300 hover:bg-slate-800 px-8 py-6 text-lg rounded-lg transition-all"
              onClick={() => document.getElementById('features').scrollIntoView({ behavior: 'smooth' })}
            >
              Learn More
            </Button>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-16 px-6 border-y border-slate-800">
        <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-8">
          {stats.map((stat, index) => (
            <div key={index} className="text-center">
              <div className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent mb-2">
                {stat.value}
              </div>
              <div className="text-slate-400">{stat.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Translator Section */}
      <section id="translator-section" className="py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-4xl font-bold text-center mb-4">
            <span className="bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
              Try Our Translator
            </span>
          </h2>
          <p className="text-center text-slate-400 mb-12 text-lg">
            Experience bidirectional ISL translation in real-time
          </p>

          <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
            <TabsList className="grid w-full grid-cols-2 mb-8 bg-slate-900 border border-slate-800">
              <TabsTrigger 
                value="isl-to-text" 
                className="data-[state=active]:bg-blue-600 data-[state=active]:text-white"
              >
                <Camera className="w-4 h-4 mr-2" />
                ISL to Text
              </TabsTrigger>
              <TabsTrigger 
                value="text-to-isl"
                className="data-[state=active]:bg-purple-600 data-[state=active]:text-white"
              >
                <Type className="w-4 h-4 mr-2" />
                Text to ISL
              </TabsTrigger>
            </TabsList>

            <TabsContent value="isl-to-text">
              <ISLToText />
            </TabsContent>

            <TabsContent value="text-to-isl">
              <TextToISL />
            </TabsContent>
          </Tabs>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 px-6 bg-gradient-to-b from-slate-900 to-slate-950">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold text-center mb-4">
            <span className="bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
              Why Choose Beyond?
            </span>
          </h2>
          <p className="text-center text-slate-400 mb-16 text-lg">
            Powered by cutting-edge AI technology for seamless communication
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <Card key={index} className="bg-slate-900/50 border-slate-800 hover:border-blue-500/50 transition-all hover:scale-105">
                <CardHeader>
                  <div className="w-12 h-12 rounded-lg bg-blue-600/20 flex items-center justify-center mb-4 text-blue-400">
                    {feature.icon}
                  </div>
                  <CardTitle className="text-white">{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription className="text-slate-400">
                    {feature.description}
                  </CardDescription>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* About/Models Section */}
      <section id="about" className="py-20 px-6">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold text-center mb-16">
            <span className="bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
              Our Technology
            </span>
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <Card className="bg-gradient-to-br from-blue-900/20 to-slate-900 border-slate-800">
              <CardHeader>
                <CardTitle className="text-2xl text-white flex items-center gap-3">
                  <Camera className="w-8 h-8 text-blue-400" />
                  ISL Recognition Model
                </CardTitle>
              </CardHeader>
              <CardContent className="text-slate-400 space-y-2">
                <p>• Trained on 41,000+ ISL gesture images</p>
                <p>• Supports alphabets and common words</p>
                <p>• Real-time processing with WebGL acceleration</p>
                <p>• 98% accuracy in controlled environments</p>
                <p className="text-yellow-500 mt-4">Version: 2.0 (Active)</p>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-br from-purple-900/20 to-slate-900 border-slate-800">
              <CardHeader>
                <CardTitle className="text-2xl text-white flex items-center gap-3">
                  <Video className="w-8 h-8 text-purple-400" />
                  Text to ISL Model
                </CardTitle>
              </CardHeader>
              <CardContent className="text-slate-400 space-y-2">
                <p>• 150+ animated ISL sign videos</p>
                <p>• Supports English text input</p>
                <p>• Word-by-word and letter-by-letter conversion</p>
                <p>• HD quality animations (1280x720)</p>
                <p className="text-green-500 mt-4">Version: 1.5 (Active)</p>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-6 border-t border-slate-800">
        <div className="max-w-7xl mx-auto text-center text-slate-500">
          <p>© 2025 Beyond - Bridging Communication Gaps with AI</p>
          <p className="text-sm mt-2">Making the world more accessible, one sign at a time</p>
        </div>
      </footer>

      {/* Chatbot */}
      <Chatbot />
    </div>
  );
};

export default Home;