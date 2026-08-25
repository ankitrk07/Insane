// Minimal shape of the global window.Razorpay constructor injected by
// https://checkout.razorpay.com/v1/checkout.js — see loadRazorpayCheckout().
export type RazorpayCheckoutOptions = {
  key: string;
  order_id?: string;
  subscription_id?: string;
  name: string;
  description?: string;
  handler: (response: Record<string, string>) => void;
  modal?: { ondismiss?: () => void };
};

declare global {
  interface Window {
    Razorpay: new (options: RazorpayCheckoutOptions) => { open: () => void };
  }
}

let loadPromise: Promise<void> | null = null;

export function loadRazorpayCheckout(): Promise<void> {
  if (typeof window === "undefined") return Promise.resolve();
  if (window.Razorpay) return Promise.resolve();
  if (loadPromise) return loadPromise;

  loadPromise = new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = "https://checkout.razorpay.com/v1/checkout.js";
    script.onload = () => resolve();
    script.onerror = () => reject(new Error("Failed to load Razorpay checkout"));
    document.body.appendChild(script);
  });

  return loadPromise;
}
