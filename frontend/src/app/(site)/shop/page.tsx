import { getSiteTexts } from "@/lib/api";
import ShopExperience from "@/components/shop/ShopExperience";
import { getProducts } from "@/lib/api";

export default async function ShopPage() {
  const [products, siteTexts] = await Promise.all([getProducts(), getSiteTexts()]);

  return <ShopExperience products={products} title={siteTexts["shop.title"]} intro={siteTexts["shop.intro"]} contactNote={siteTexts["shop.contact_note"]} />;
}
