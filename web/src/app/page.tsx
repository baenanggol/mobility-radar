import { BidExplorer } from "@/components/BidExplorer";
import { Hero } from "@/components/Hero";
import { loadBids } from "@/lib/bids";

export default function HomePage() {
  const data = loadBids();
  return (
    <BidExplorer
      bids={data.bids}
      newSince={data.new_since}
      generatedAt={data.generated_at}
      hero={<Hero generatedAt={data.generated_at} />}
    />
  );
}
