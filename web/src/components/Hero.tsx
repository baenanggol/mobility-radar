import { formatDateTime } from "@/lib/format";

export function Hero({ generatedAt }: { generatedAt: string }) {
  return (
    <header className="hero">
      <div className="hero-text">
        <h1>모빌리티 입찰공고를 한눈에 확인하기</h1>
        <p>
          자율주행, ITS, 주차, 전기차 충전 등 모빌리티 키워드가 들어간 나라장터 입찰공고를 모았습니다. 최근 7일치를 평일
          아침에 새로 불러옵니다.
        </p>
        <p className="muted small">{formatDateTime(generatedAt)} 기준</p>
      </div>
      <svg className="hero-art" viewBox="0 0 240 150" aria-hidden="true">
        <rect x="10" y="20" width="160" height="104" rx="12" fill="#E3F1EE" />
        <rect x="26" y="40" width="70" height="10" rx="5" fill="#0F766E" opacity="0.8" />
        <rect x="26" y="60" width="128" height="8" rx="4" fill="#fff" />
        <rect x="26" y="76" width="110" height="8" rx="4" fill="#fff" />
        <rect x="26" y="92" width="90" height="8" rx="4" fill="#fff" />
        <rect x="140" y="64" width="86" height="72" rx="12" fill="#fff" stroke="#C9D3CE" />
        <rect x="152" y="104" width="12" height="20" rx="3" fill="#0F766E" />
        <rect x="172" y="92" width="12" height="32" rx="3" fill="#F4A340" />
        <rect x="192" y="78" width="12" height="46" rx="3" fill="#0F766E" opacity="0.6" />
        <circle cx="206" cy="30" r="16" fill="#F4A340" />
        <path d="M199 30h14M206 23v14" stroke="#fff" strokeWidth="3" strokeLinecap="round" />
      </svg>
    </header>
  );
}
