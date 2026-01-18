import React, { useState, useEffect, useMemo } from 'react';
import { 
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer 
} from 'recharts';
import { 
  Zap, Battery, TrendingUp, Clock, ShieldCheck, Activity, ArrowUpRight 
} from 'lucide-react';

// --- 1. UTILS & CONSTANTS ---
const CONFIG = {
  REFRESH_RATE: 3000,
  MAX_DATA_POINTS: 20,
  PEAK_START: 16,
  PEAK_END: 21
};

const generateDataPoint = (step, currentSoc) => {
  const hour = (step % 24);
  const isPeak = hour >= CONFIG.PEAK_START && hour <= CONFIG.PEAK_END;
  const price = isPeak ? 0.48 : 0.14;
  const baseLoad = 750 + Math.sin((hour / 24) * Math.PI * 2 - Math.PI / 2) * 350 + (Math.random() * 40);
  
  return {
    hour,
    isPeak,
    price,
    load: parseFloat(baseLoad.toFixed(2)),
    timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  };
};

// --- 2. SUB-COMPONENTS ---

const MetricCard = ({ title, value, icon, subtitle, trend, progress, colorClass = "text-indigo-600" }) => (
  <div className="bg-white border border-slate-200 p-5 rounded-3xl shadow-sm hover:shadow-md transition-all">
    <div className="flex justify-between items-start mb-4">
      <div className="p-2 bg-slate-50 rounded-xl">{icon}</div>
      {trend && (
        <span className="flex items-center text-xs font-bold text-emerald-600 bg-emerald-50 px-2 py-1 rounded-lg">
          <ArrowUpRight size={14} /> {trend}
        </span>
      )}
    </div>
    <p className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-1">{title}</p>
    <h2 className="text-2xl font-bold text-slate-800">{value}</h2>
    <p className="text-xs font-medium text-slate-500 mt-1">{subtitle}</p>
    {progress !== undefined && (
      <div className="mt-4 w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
        <div className={`h-full transition-all duration-1000 ${colorClass.replace('text', 'bg')}`} 
             style={{ width: `${progress}%` }} />
      </div>
    )}
  </div>
);

const StrategyCard = ({ action, confidence }) => {
  const themes = {
    'DISCHARGE': 'bg-emerald-600 shadow-emerald-100',
    'CHARGE': 'bg-amber-500 shadow-amber-100',
    'HOLD': 'bg-slate-800 shadow-slate-100'
  };

  return (
    <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm">
      <h3 className="font-bold text-slate-800 mb-4 flex items-center gap-2">
        <ShieldCheck size={20} className="text-indigo-600" /> RL Policy Action
      </h3>
      <div className={`p-6 rounded-2xl text-center transition-all duration-500 text-white shadow-lg ${themes[action]}`}>
        <p className="text-xs uppercase font-bold opacity-80 mb-1">Current Strategy</p>
        <p className="text-3xl font-black tracking-widest">{action}</p>
      </div>
      <div className="mt-6 space-y-4">
        <div className="flex justify-between items-center text-sm">
          <span className="text-slate-500">Agent Confidence</span>
          <span className="font-bold text-slate-800">{confidence}%</span>
        </div>
        <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
          <div className="bg-indigo-600 h-full" style={{ width: `${confidence}%` }} />
        </div>
      </div>
    </div>
  );
};

// --- 3. MAIN APPLICATION ---

export default function App() {
  const [data, setData] = useState([]);
  const [step, setStep] = useState(0);
  const [metrics, setMetrics] = useState({
    soc: 55.4,
    savings: 142050.50,
    action: 'HOLD'
  });

  // Simulation Loop
  useEffect(() => {
    const timer = setInterval(() => setStep(s => s + 1), CONFIG.REFRESH_RATE);
    return () => clearInterval(timer);
  }, []);

  // Logic Processor
  useEffect(() => {
    const raw = generateDataPoint(step);
    let action = 'HOLD';
    let optLoad = raw.load;
    let newSoc = metrics.soc;

    // Simple RL-like decision boundary
    if (raw.isPeak && newSoc > 20) {
      action = 'DISCHARGE';
      optLoad -= 120;
      newSoc -= 0.35;
    } else if (!raw.isPeak && newSoc < 95) {
      action = 'CHARGE';
      optLoad += 100;
      newSoc += 0.22;
    }

    const entry = { ...raw, optimizedLoad: parseFloat(optLoad.toFixed(2)) };
    
    setData(prev => [...prev.slice(-(CONFIG.MAX_DATA_POINTS - 1)), entry]);
    setMetrics(prev => ({
      soc: parseFloat(newSoc.toFixed(2)),
      action,
      savings: prev.savings + (raw.isPeak ? 0.85 : 0.12)
    }));
  }, [step]);

  return (
    <div className="min-h-screen bg-[#f8fafc] p-4 md:p-8 text-slate-900">
      <header className="max-w-7xl mx-auto mb-8 flex flex-col md:flex-row justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <div className="bg-indigo-600 p-1.5 rounded-lg"><Zap size={20} className="text-white" /></div>
            <h1 className="text-2xl font-bold">RL-Energy Core</h1>
          </div>
          <p className="text-slate-500 text-sm">Optimizing load distribution via high-precision telemetry</p>
        </div>
        <div className="flex items-center gap-3 bg-white border border-slate-200 px-4 py-2 rounded-2xl shadow-sm">
          <div className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
          <span className="text-sm font-bold text-slate-600 uppercase tracking-tighter">Live Stream</span>
        </div>
      </header>

      <main className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* KPI Section */}
        <div className="lg:col-span-3 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricCard 
            title="Building Load" 
            value={`${data[data.length - 1]?.load || 0} kW`} 
            icon={<Activity size={20} className="text-indigo-600" />}
            subtitle="Active Demand"
          />
          <MetricCard 
            title="Battery SoC" 
            value={`${metrics.soc}%`} 
            icon={<Battery size={20} className="text-amber-500" />}
            subtitle={`Mode: ${metrics.action}`}
            progress={metrics.soc}
            colorClass="text-amber-500"
          />
          <MetricCard 
            title="Savings" 
            value={`$${metrics.savings.toLocaleString(undefined, {minimumFractionDigits: 2})}`} 
            icon={<TrendingUp size={20} className="text-emerald-600" />}
            subtitle="Efficiency Gain"
            trend="+14.2%"
          />
          <MetricCard 
            title="Grid Price" 
            value={`$${data[data.length - 1]?.price.toFixed(2) || 0}/kWh`} 
            icon={<Clock size={20} className="text-slate-600" />}
            subtitle="Real-time Rate"
          />
        </div>

        {/* Chart Area */}
        <div className="lg:col-span-2 bg-white border border-slate-200 rounded-3xl p-6 shadow-sm">
          <h3 className="font-bold mb-6">Performance Delta (kW)</h3>
          <div className="h-[350px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data}>
                <defs>
                  <linearGradient id="opt" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#4f46e5" stopOpacity={0.1}/>
                    <stop offset="95%" stopColor="#4f46e5" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="timestamp" fontSize={10} axisLine={false} tickLine={false} />
                <YAxis fontSize={10} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                <Area type="monotone" dataKey="load" stroke="#cbd5e1" fill="transparent" strokeWidth={2} />
                <Area type="monotone" dataKey="optimizedLoad" stroke="#4f46e5" fill="url(#opt)" strokeWidth={3} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Policy Sideboard */}
        <div className="space-y-6">
          <StrategyCard action={metrics.action} confidence={94} />
          <div className="bg-indigo-900 rounded-3xl p-6 text-white relative overflow-hidden">
            <h4 className="font-bold mb-2">Agent Status</h4>
            <p className="text-indigo-200 text-sm">Policy v4.2 active. Peak-shaving engaged based on price forecast.</p>
            <Zap className="absolute -bottom-4 -right-4 text-white opacity-10" size={100} />
          </div>
        </div>
      </main>
    </div>
  );
}