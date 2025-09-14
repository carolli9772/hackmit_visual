import React from 'react';

const MusicBackground = () => {
  return (
    <div className="fixed inset-0 overflow-hidden pointer-events-none z-0 opacity-40">
      {/* Wavy staff lines */}
      <svg
        className="absolute inset-0 w-full h-full"
        viewBox="0 0 1200 800"
        preserveAspectRatio="none"
      >
        {/* Staff lines - positioned lower to align with upload box */}
        <path d="M0,400 Q300,350 600,400 T1200,400" fill="none" stroke="#B8D8BA" strokeWidth="3" />
        <path d="M0,430 Q300,380 600,430 T1200,430" fill="none" stroke="#D9DBBC" strokeWidth="3" />
        <path d="M0,460 Q300,410 600,460 T1200,460" fill="none" stroke="#FCDDBC" strokeWidth="3" />
        <path d="M0,490 Q300,440 600,490 T1200,490" fill="none" stroke="#EF959D" strokeWidth="3" />
        <path d="M0,520 Q300,470 600,520 T1200,520" fill="none" stroke="#69585F" strokeWidth="3" />

        {/* Floating music notes - many more, positioned around staff lines */}
        <g className="music-notes">
          {/* Notes on first line - grouped for synchronized animation */}
          <g>
            <rect x="105" y="375" width="2" height="35" fill="#B8D8BA" />
            <circle cx="101" cy="410" r="5" fill="#B8D8BA" />
          </g>

          <g>
            <rect x="305" y="385" width="2" height="35" fill="#D9DBBC" />
            <circle cx="301" cy="420" r="5" fill="#D9DBBC" />
          </g>

          <g>
            <rect x="505" y="375" width="2" height="35" fill="#FCDDBC" />
            <circle cx="501" cy="410" r="5" fill="#FCDDBC" />
          </g>

          <g>
            <rect x="705" y="385" width="2" height="35" fill="#EF959D" />
            <circle cx="701" cy="420" r="5" fill="#EF959D" />
          </g>

          <g>
            <rect x="905" y="375" width="2" height="35" fill="#69585F" />
            <circle cx="901" cy="410" r="5" fill="#69585F" />
          </g>

          <g>
            <rect x="1105" y="385" width="2" height="35" fill="#B8D8BA" />
            <circle cx="1101" cy="420" r="5" fill="#B8D8BA" />
          </g>

          {/* Notes on second line */}
          <g>
            <rect x="155" y="405" width="2" height="35" fill="#D9DBBC" />
            <circle cx="151" cy="440" r="5" fill="#D9DBBC" />
          </g>

          <g>
            <rect x="355" y="415" width="2" height="35" fill="#FCDDBC" />
            <circle cx="351" cy="450" r="5" fill="#FCDDBC" />
          </g>

          <g>
            <rect x="555" y="405" width="2" height="35" fill="#EF959D" />
            <circle cx="551" cy="440" r="5" fill="#EF959D" />
          </g>

          <g>
            <rect x="755" y="415" width="2" height="35" fill="#69585F" />
            <circle cx="751" cy="450" r="5" fill="#69585F" />
          </g>

          <g>
            <rect x="955" y="405" width="2" height="35" fill="#B8D8BA" />
            <circle cx="951" cy="440" r="5" fill="#B8D8BA" />
          </g>

          {/* Notes on third line */}
          <g>
            <rect x="205" y="435" width="2" height="35" fill="#FCDDBC" />
            <circle cx="201" cy="470" r="5" fill="#FCDDBC" />
          </g>

          <g>
            <rect x="405" y="445" width="2" height="35" fill="#EF959D" />
            <circle cx="401" cy="480" r="5" fill="#EF959D" />
          </g>

          <g>
            <rect x="605" y="435" width="2" height="35" fill="#69585F" />
            <circle cx="601" cy="470" r="5" fill="#69585F" />
          </g>

          <g>
            <rect x="805" y="445" width="2" height="35" fill="#B8D8BA" />
            <circle cx="801" cy="480" r="5" fill="#B8D8BA" />
          </g>

          <g>
            <rect x="1005" y="435" width="2" height="35" fill="#D9DBBC" />
            <circle cx="1001" cy="470" r="5" fill="#D9DBBC" />
          </g>

          {/* Notes on fourth line */}
          <g>
            <rect x="255" y="465" width="2" height="35" fill="#EF959D" />
            <circle cx="251" cy="500" r="5" fill="#EF959D" />
          </g>

          <g>
            <rect x="455" y="475" width="2" height="35" fill="#69585F" />
            <circle cx="451" cy="510" r="5" fill="#69585F" />
          </g>

          <g>
            <rect x="655" y="465" width="2" height="35" fill="#B8D8BA" />
            <circle cx="651" cy="500" r="5" fill="#B8D8BA" />
          </g>

          <g>
            <rect x="855" y="475" width="2" height="35" fill="#D9DBBC" />
            <circle cx="851" cy="510" r="5" fill="#D9DBBC" />
          </g>

          <g>
            <rect x="1055" y="465" width="2" height="35" fill="#FCDDBC" />
            <circle cx="1051" cy="500" r="5" fill="#FCDDBC" />
          </g>

          {/* Notes on fifth line */}
          <g>
            <rect x="130" y="495" width="2" height="35" fill="#69585F" />
            <circle cx="126" cy="530" r="5" fill="#69585F" />
          </g>

          <g>
            <rect x="330" y="505" width="2" height="35" fill="#B8D8BA" />
            <circle cx="326" cy="540" r="5" fill="#B8D8BA" />
          </g>

          <g>
            <rect x="530" y="495" width="2" height="35" fill="#D9DBBC" />
            <circle cx="526" cy="530" r="5" fill="#D9DBBC" />
          </g>

          <g>
            <rect x="730" y="505" width="2" height="35" fill="#FCDDBC" />
            <circle cx="726" cy="540" r="5" fill="#FCDDBC" />
          </g>

          <g>
            <rect x="930" y="495" width="2" height="35" fill="#EF959D" />
            <circle cx="926" cy="530" r="5" fill="#EF959D" />
          </g>
        </g>
      </svg>

      {/* Additional decorative elements */}
      <div className="absolute inset-0">
        {/* Treble clef symbols */}
        <div
          className="absolute text-4xl opacity-60"
          style={{
            top: '45%',
            left: '5%',
            transform: 'rotate(-10deg)',
            fontFamily: 'serif',
            color: '#B8D8BA'
          }}
        >
          𝄞
        </div>
        <div
          className="absolute text-3xl opacity-60"
          style={{
            top: '50%',
            right: '10%',
            transform: 'rotate(8deg)',
            fontFamily: 'serif',
            color: '#D9DBBC'
          }}
        >
          𝄞
        </div>
        <div
          className="absolute text-4xl opacity-60"
          style={{
            top: '55%',
            left: '75%',
            transform: 'rotate(-5deg)',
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