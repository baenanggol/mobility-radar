import Link from "next/link";

export function Sidebar() {
  return (
    <aside className="sidebar">
      <Link href="/" className="brand">
        <svg viewBox="0 0 32 32" width="32" height="32" aria-hidden="true">
          <rect width="32" height="32" rx="8" fill="#0F766E" />
          <circle cx="16" cy="16" r="9" fill="none" stroke="#fff" strokeWidth="2" />
          <circle cx="16" cy="16" r="4" fill="none" stroke="#fff" strokeWidth="2" />
          <path d="M16 16l7-7" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
        </svg>
        <span>
          <strong>모빌리티 레이더</strong>
          <small>나라장터 입찰공고</small>
        </span>
      </Link>
      <nav aria-label="주 메뉴" className="side-nav">
        <Link href="/" aria-current="page">
          공고 목록
        </Link>
        <a href="https://www.g2b.go.kr/" target="_blank" rel="noopener noreferrer">
          나라장터 바로가기
        </a>
      </nav>
      <p className="side-note">출처: 나라장터 입찰공고(용역, 물품)
        <br />
        평일 아침 7시에 갱신됩니다.
      </p>
    </aside>
  );
}
