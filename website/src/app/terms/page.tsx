import type { Metadata } from "next";
import Link from "next/link";
import { Navbar } from "@/components/layout/navbar";
import { Footer } from "@/components/layout/footer";
import { siteConfig } from "@/config/site";

export const metadata: Metadata = {
  title: `Terms & Conditions — ${siteConfig.name}`,
  description: `Terms and Conditions for using ${siteConfig.fullName} and its official website.`,
};

export default function TermsPage() {
  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground">
      <Navbar />

      <main className="flex-1 py-20 md:py-28">
        <div className="container mx-auto px-6 md:px-12 max-w-3xl space-y-10">
          <header className="space-y-4 border-b border-slate-200/80 dark:border-white/[0.08] pb-8">
            <p className="text-xs font-mono uppercase tracking-widest text-dw-emerald">
              Legal
            </p>
            <h1 className="text-4xl font-bold tracking-tight text-slate-900 dark:text-white">
              Terms &amp; Conditions
            </h1>
            <p className="text-sm font-mono text-slate-500 dark:text-foreground/60">
              Last updated: December 2026
            </p>
          </header>

          <div className="space-y-8 text-base text-slate-700 dark:text-foreground/80 leading-relaxed">
            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                1. Acceptance of Terms
              </h2>
              <p>
                By downloading, installing, or using {siteConfig.fullName} (&ldquo;the Software&rdquo;) or visiting this website, you agree to be bound by these Terms &amp; Conditions. If you do not agree, please do not use the Software.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                2. License &amp; Open-Source Use
              </h2>
              <p>
                {siteConfig.fullName} is provided free of charge for personal and productivity use. Source code and releases are governed by the license published in the official{" "}
                <Link
                  href={siteConfig.links.github}
                  target="_blank"
                  rel="noreferrer"
                  className="text-dw-emerald hover:underline"
                >
                  GitHub repository
                </Link>
                . You may not redistribute modified versions under the official {siteConfig.name} name or imply official endorsement without permission.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                3. Local-First Operation
              </h2>
              <p>
                The Software operates locally on your Windows device. You are solely responsible for backing up or managing any local configuration or usage history stored on your machine.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                4. Disclaimer of Warranties
              </h2>
              <p>
                The Software is provided &ldquo;AS IS&rdquo; and &ldquo;AS AVAILABLE&rdquo;, without warranty of any kind, express or implied, including but not limited to merchantability, fitness for a particular purpose, or non-infringement. In no event shall {siteConfig.developer} or contributors be liable for any claim, damages, or other liability arising from the use of the Software.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                5. Changes to These Terms
              </h2>
              <p>
                We may update these Terms &amp; Conditions from time to time. Continued use of the Software or website after changes are posted constitutes acceptance of the revised terms.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                6. Contact
              </h2>
              <p>
                Questions about these terms can be raised via our{" "}
                <Link
                  href={siteConfig.links.contactSupport}
                  target="_blank"
                  rel="noreferrer"
                  className="text-dw-emerald hover:underline"
                >
                  GitHub Issues page
                </Link>
                .
              </p>
            </section>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
