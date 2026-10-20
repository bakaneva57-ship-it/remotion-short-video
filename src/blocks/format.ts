// 57200 -> "57,2K", 1392 -> "1 392"
export const formatViews = (value: number): string => {
  if (value >= 10000) {
    return `${(value / 1000).toFixed(1).replace(".", ",")}K`;
  }

  return String(Math.round(value)).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
};
