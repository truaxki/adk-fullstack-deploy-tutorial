"use client";

import { useState, useEffect } from "react";
import { ChatProvider } from "@/components/chat/ChatProvider";
import { ChatLayout } from "@/components/chat/ChatLayout";

/**
 * Test Page for AI Thought Transparency
 * 
 * This page is specifically designed to test and verify that AI thought transparency
 * features work correctly in both local development and Vercel deployment.
 * 
 * Test scenarios:
 * 1. Simple greeting - should show basic thinking process
 * 2. Complex question - should show multiple thought sections
 * 3. Real-time streaming - verify thoughts appear during processing
 * 4. Session history - verify thoughts persist after reload
 */
export default function ChatTestPage() {
  const [debugInfo, setDebugInfo] = useState<{
    environment: string;
    timestamp: string;
    userAgent: string;
  } | null>(null);

  useEffect(() => {
    setDebugInfo({
      environment: process.env.NODE_ENV || 'development',
      timestamp: new Date().toISOString(),
      userAgent: navigator.userAgent
    });
  }, []);

  return (
    <div className="min-h-screen bg-slate-900">
      {/* Test Page Header */}
      <div className="bg-slate-800 border-b border-slate-700 p-4">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-2xl font-bold text-white mb-2">
            🧪 AI Thought Transparency Test Page
          </h1>
          <p className="text-slate-300 mb-4">
            This page is designed to test AI thought transparency features in production.
          </p>
          
          {/* Debug Information */}
          {debugInfo && (
            <div className="bg-slate-700 rounded-lg p-3 text-sm">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-2 text-slate-300">
                <div>
                  <span className="text-slate-400">Environment:</span>{" "}
                  <span className="text-emerald-400 font-mono">{debugInfo.environment}</span>
                </div>
                <div>
                  <span className="text-slate-400">Timestamp:</span>{" "}
                  <span className="text-slate-400 font-mono text-xs">
                    {debugInfo.timestamp}
                  </span>
                </div>
                <div>
                  <span className="text-slate-400">Browser:</span>{" "}
                  <span className="text-slate-400 font-mono text-xs">
                    {debugInfo.userAgent.includes('Chrome') ? 'Chrome' : 
                     debugInfo.userAgent.includes('Firefox') ? 'Firefox' : 
                     debugInfo.userAgent.includes('Safari') ? 'Safari' : 'Other'}
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Test Scenarios Instructions */}
      <div className="max-w-4xl mx-auto p-4">
        <div className="bg-blue-900/20 border border-blue-500/30 rounded-lg p-4 mb-6">
          <h2 className="text-lg font-semibold text-blue-300 mb-3">
            🎯 Test Scenarios
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div className="space-y-2">
              <div className="text-slate-300">
                <span className="text-emerald-400 font-mono">Test 1:</span> Simple greeting
              </div>
              <div className="text-slate-400 pl-4">
                Try: &ldquo;Hello&rdquo; or &ldquo;Hi there&rdquo;
              </div>
              <div className="text-slate-400 pl-4">
                Expected: Basic thinking process visible
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="text-slate-300">
                <span className="text-emerald-400 font-mono">Test 2:</span> Complex question
              </div>
              <div className="text-slate-400 pl-4">
                Try: &ldquo;Help me plan a project&rdquo;
              </div>
              <div className="text-slate-400 pl-4">
                Expected: Multiple thought sections
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="text-slate-300">
                <span className="text-emerald-400 font-mono">Test 3:</span> Real-time streaming
              </div>
              <div className="text-slate-400 pl-4">
                Watch for: Timeline appears before final response
              </div>
              <div className="text-slate-400 pl-4">
                Expected: &ldquo;🤔 AI Thinking&rdquo; sections stream in real-time
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="text-slate-300">
                <span className="text-emerald-400 font-mono">Test 4:</span> Session persistence
              </div>
              <div className="text-slate-400 pl-4">
                Action: Refresh page after conversation
              </div>
              <div className="text-slate-400 pl-4">
                Expected: Thoughts remain visible in history
              </div>
            </div>
          </div>
        </div>

        {/* Success Criteria */}
        <div className="bg-emerald-900/20 border border-emerald-500/30 rounded-lg p-4 mb-6">
          <h2 className="text-lg font-semibold text-emerald-300 mb-3">
            ✅ Success Criteria
          </h2>
          <ul className="space-y-2 text-sm text-slate-300">
            <li className="flex items-start gap-2">
              <span className="text-emerald-400 mt-1">•</span>
              <span>Activity Timeline appears immediately when AI starts processing</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-emerald-400 mt-1">•</span>
              <span>&ldquo;🤔 AI Thinking&rdquo; sections show AI reasoning in real-time</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-emerald-400 mt-1">•</span>
              <span>Both thoughts AND final response are visible simultaneously</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-emerald-400 mt-1">•</span>
              <span>Browser console shows &ldquo;thoughtPartsCount: 1+&rdquo; (not 0)</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-emerald-400 mt-1">•</span>
              <span>Thoughts persist when session is reloaded</span>
            </li>
          </ul>
        </div>

        {/* Debugging Tips */}
        <div className="bg-yellow-900/20 border border-yellow-500/30 rounded-lg p-4 mb-6">
          <h2 className="text-lg font-semibold text-yellow-300 mb-3">
            🔧 Debugging Tips
          </h2>
          <ul className="space-y-2 text-sm text-slate-300">
            <li className="flex items-start gap-2">
              <span className="text-yellow-400 mt-1">•</span>
              <span>Open browser DevTools (F12) and check Console for SSE parser logs</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-yellow-400 mt-1">•</span>
              <span>Look for &ldquo;🧠 [SSE PARSER] Thought extraction&rdquo; messages</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-yellow-400 mt-1">•</span>
              <span>Check Network tab for SSE connection and data flow</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-yellow-400 mt-1">•</span>
              <span>If no thoughts appear, check that timeline auto-expands</span>
            </li>
          </ul>
        </div>

        {/* Quick Test Buttons */}
        <div className="bg-purple-900/20 border border-purple-500/30 rounded-lg p-4 mb-6">
          <h2 className="text-lg font-semibold text-purple-300 mb-3">
            ⚡ Quick Test Messages
          </h2>
          <p className="text-slate-400 text-sm mb-3">
            Click these buttons to quickly send test messages and observe thought transparency:
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            <div className="space-y-2">
              <button 
                className="w-full bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                onClick={() => {
                  const input = document.querySelector('textarea[placeholder*="message"]') as HTMLTextAreaElement;
                  const submitBtn = document.querySelector('button[type="submit"]') as HTMLButtonElement;
                  if (input && submitBtn) {
                    input.value = "Hello! Can you help me understand how you think through problems?";
                    input.focus();
                    // Trigger input event to update React state
                    const event = new Event('input', { bubbles: true });
                    input.dispatchEvent(event);
                  }
                }}
              >
                🧪 Test Basic Thinking
              </button>
              
              <button 
                className="w-full bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                onClick={() => {
                  const input = document.querySelector('textarea[placeholder*="message"]') as HTMLTextAreaElement;
                  const submitBtn = document.querySelector('button[type="submit"]') as HTMLButtonElement;
                  if (input && submitBtn) {
                    input.value = "I need help creating a complex project plan with multiple phases, dependencies, and deliverables. Can you walk me through your planning process?";
                    input.focus();
                    const event = new Event('input', { bubbles: true });
                    input.dispatchEvent(event);
                  }
                }}
              >
                🚀 Test Complex Planning
              </button>
            </div>
            
            <div className="space-y-2">
              <button 
                className="w-full bg-orange-600 hover:bg-orange-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                onClick={() => {
                  console.log('🔍 [TEST PAGE] Browser environment check:', {
                    userAgent: navigator.userAgent,
                    location: window.location.href,
                    timestamp: new Date().toISOString(),
                    consoleSupported: typeof console !== 'undefined',
                    fetchSupported: typeof fetch !== 'undefined'
                  });
                  alert('Check browser console for environment details');
                }}
              >
                🔍 Check Browser Console
              </button>
              
              <button 
                className="w-full bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                onClick={() => {
                  // Clear console for clean debugging
                  console.clear();
                  console.log('🧪 [TEST PAGE] Console cleared - ready for fresh debugging');
                  console.log('💡 [TEST PAGE] Send a message now and watch for SSE parser logs');
                }}
              >
                🧹 Clear Console & Start Fresh
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Chat Interface */}
      <div className="max-w-4xl mx-auto">
        <ChatProvider>
          <ChatLayout />
        </ChatProvider>
      </div>
    </div>
  );
}