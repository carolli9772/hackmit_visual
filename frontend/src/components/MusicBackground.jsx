import React from 'react';

const MusicBackground = () => {
  return (
    <div className="fixed inset-0 overflow-hidden pointer-events-none z-0 opacity-20">
      {/* Wavy staff lines */}
      <svg
        className="absolute inset-0 w-full h-full"
        viewBox="0 0 1200 800"
        preserveAspectRatio="none"
      >
        {/* Staff lines - direct paths instead of use elements */}
        <path d="M0,150 Q300,100 600,150 T1200,150" fill="none" stroke="#B8D8BA" strokeWidth="2" />
        <path d="M0,200 Q300,150 600,200 T1200,200" fill="none" stroke="#B8D8BA" strokeWidth="2" />
        <path d="M0,250 Q300,200 600,250 T1200,250" fill="none" stroke="#B8D8BA" strokeWidth="2" />
        <path d="M0,300 Q300,250 600,300 T1200,300" fill="none" stroke="#B8D8BA" strokeWidth="2" />
        <path d="M0,350 Q300,300 600,350 T1200,350" fill="none" stroke="#B8D8BA" strokeWidth="2" />

        {/* Floating music notes */}
        <g className="music-notes">
          <circle cx="200" cy="140" r="4" fill="#D9DBBC" />
          <rect x="204" y="120" width="1" height="30" fill="#D9DBBC" />

          <circle cx="450" cy="180" r="4" fill="#FCDDBC" />
          <rect x="454" y="160" width="1" height="30" fill="#FCDDBC" />

          <circle cx="700" cy="220" r="4" fill="#EF959D" />
          <rect x="704" y="200" width="1" height="30" fill="#EF959D" />

          <circle cx="950" cy="160" r="4" fill="#69585F" />
          <rect x="954" y="140" width="1" height="30" fill="#69585F" />

          <circle cx="350" cy="260" r="4" fill="#B8D8BA" />
          <rect x="354" y="240" width="1" height="30" fill="#B8D8BA" />

          <circle cx="600" cy="300" r="4" fill="#D9DBBC" />
          <rect x="604" y="280" width="1" height="30" fill="#D9DBBC" />

          <circle cx="850" cy="280" r="4" fill="#FCDDBC" />
          <rect x="854" y="260" width="1" height="30" fill="#FCDDBC" />
        </g>
      </svg>

      {/* Additional decorative elements */}
      <div className="absolute inset-0">
        {/* Treble clef symbols */}
        <div
          className="absolute text-6xl opacity-40"
          style={{
            top: '20%',
            left: '10%',
            transform: 'rotate(-15deg)',
            fontFamily: 'serif',
            color: '#B8D8BA'
          }}
        >
          𝄞
        </div>
        <div
          className="absolute text-4xl opacity-40"
          style={{
            top: '60%',
            right: '15%',
            transform: 'rotate(12deg)',
            fontFamily: 'serif',
            color: '#D9DBBC'
          }}
        >
          𝄞
        </div>
        <div
          className="absolute text-5xl opacity-40"
          style={{
            bottom: '30%',
            left: '70%',
            transform: 'rotate(-8deg)',
            fontFamily: 'serif',
            color: '#FCDDBC'
          }}
        >
          ♪
        </div>
      </div>
    </div>
  );
};

export default MusicBackground;