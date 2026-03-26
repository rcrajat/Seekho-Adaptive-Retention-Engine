"""Seed the database with sample video transcripts for demo purposes."""

import sqlite3
import json
import os
import sys

# Try to fetch real transcripts, fall back to curated ones
try:
    from youtube_transcript_api import YouTubeTranscriptApi
    HAS_YT_API = True
except ImportError:
    HAS_YT_API = False

DB_PATH = os.path.join(os.path.dirname(__file__), "seekho.db")

# Curated YouTube videos with clear prerequisite chain
VIDEOS = [
    {
        "title": "Digital Marketing Funnel Explained",
        "topic": "Marketing Fundamentals",
        "youtube_id": "wHBkDJmwSFo",
        "fallback_transcript": """
Welcome to understanding the digital marketing funnel. Today we're going to break down how customers move from first hearing about your brand to becoming loyal customers.

The marketing funnel is a model that represents the customer journey. Think of it as an actual funnel — wide at the top, narrow at the bottom. At each stage, some people drop off, and the ones who remain move closer to making a purchase.

Let's start with the top of the funnel, or TOFU. This is the awareness stage. Here, potential customers first discover your brand. They might find you through social media posts, blog articles, YouTube videos, or online ads. The goal at this stage isn't to sell — it's to educate and attract. You want to create content that solves problems your audience has. For example, a fitness brand might post workout tips on Instagram. They're not selling protein powder yet — they're building awareness.

The middle of the funnel, or MOFU, is the consideration stage. Now people know you exist, and they're evaluating whether your product or service is right for them. This is where you provide more detailed content — comparison guides, case studies, webinars, email newsletters. You're building trust and showing expertise. A key metric here is engagement rate — are people opening your emails? Are they downloading your guides?

The bottom of the funnel, BOFU, is the conversion stage. This is where the magic happens — people actually buy. Your tactics here include free trials, demos, discount codes, testimonials, and strong calls-to-action. The key metric is conversion rate — what percentage of your leads become paying customers?

But the funnel doesn't end at purchase! There's a crucial stage many marketers forget — retention and advocacy. Happy customers become repeat buyers and brand advocates. They leave reviews, refer friends, and create user-generated content. Your customer lifetime value, or CLV, depends on how well you nurture post-purchase relationships.

Let me share some important metrics for each stage. Awareness metrics include reach, impressions, and website traffic. Consideration metrics include email open rates, content downloads, and time on page. Conversion metrics include conversion rate, cost per acquisition, and average order value. Retention metrics include repeat purchase rate, Net Promoter Score, and customer lifetime value.

Remember, the funnel isn't always linear. Customers might jump stages, go backward, or take weeks to move from awareness to purchase. The key is having the right content and touchpoints at every stage. Track your metrics at each level, identify where people drop off, and optimize those specific areas.

To summarize: awareness at the top brings people in, consideration in the middle nurtures their interest, conversion at the bottom closes the deal, and retention keeps them coming back. Master each stage, and you'll build a sustainable marketing engine.
"""
    },
    {
        "title": "SEO Fundamentals: Ranking on Google",
        "topic": "Search Engine Optimization",
        "youtube_id": "DvwS7cV9GmQ",
        "fallback_transcript": """
Let's talk about SEO — Search Engine Optimization. If you understand the marketing funnel, SEO is one of the most powerful tools for filling the top of that funnel with organic traffic. Instead of paying for every visitor, you earn them by ranking high on Google.

So how does Google decide what to show? Google's algorithm looks at hundreds of factors, but they boil down to three main categories: relevance, authority, and user experience.

Let's start with keyword research — the foundation of SEO. Keywords are the words and phrases people type into Google. Your job is to find keywords that your target audience is searching for, and then create content that answers those queries better than anyone else. Tools like Google Keyword Planner, Ahrefs, or SEMrush help you discover keywords, their search volume, and competition level. A great strategy is targeting long-tail keywords — specific phrases with lower competition. Instead of targeting "marketing" with millions of competitors, target "digital marketing funnel for small businesses."

Next is on-page SEO. This is everything you control on your own website. Your title tag is the most important on-page element — it should include your target keyword and be compelling enough to click. Meta descriptions don't directly affect rankings but influence click-through rate. Use header tags (H1, H2, H3) to structure your content logically. Include your keyword naturally in the first 100 words, in headers, and throughout the content — but never stuff keywords unnaturally.

Content quality is king. Google's helpful content update prioritizes content written for humans, not search engines. Your content should be comprehensive, original, and actually useful. Aim for content that answers the searcher's intent — are they looking to learn something, buy something, or find a specific page? Matching search intent is crucial.

Now let's talk about backlinks — the backbone of off-page SEO. A backlink is when another website links to yours. Google sees backlinks as votes of confidence. The more high-quality, relevant sites linking to you, the more authoritative Google considers your site. You can earn backlinks by creating exceptional content, guest posting on relevant blogs, or building partnerships. But beware of buying links or participating in link schemes — Google penalizes these practices heavily.

Technical SEO is the behind-the-scenes work. Your site needs to load fast — aim for under 3 seconds. It must be mobile-friendly since over 60% of searches happen on mobile. Your site structure should be clean with a logical URL hierarchy. Use an XML sitemap to help Google crawl your pages, and fix any broken links or 404 errors.

Let me share key SEO metrics you should track. Organic traffic — how many visitors come from search engines. Keyword rankings — where you appear for target keywords. Domain authority — a score predicting your site's ability to rank. Bounce rate — if people leave immediately, your content might not match their intent. Click-through rate from search results — are your titles compelling?

SEO is a long game. Unlike paid ads that stop the moment you stop paying, SEO compounds over time. A well-optimized page can bring traffic for years. But it typically takes 3-6 months to see significant results. Be patient, focus on quality, and keep optimizing based on data.

The key takeaway: find what your audience is searching for, create the best content for those queries, make sure Google can find and understand your content, and earn backlinks from reputable sites. Do these consistently, and you'll build a powerful organic traffic engine.
"""
    },
    {
        "title": "Social Media Growth Strategy",
        "topic": "Social Media Marketing",
        "youtube_id": "I2pwcAVonKI",
        "fallback_transcript": """
Let's dive into building a social media growth strategy that actually works. If you've already learned about the marketing funnel and SEO, think of social media as the amplifier — it works at every stage of the funnel, from awareness to retention, and it can boost your SEO efforts by driving traffic and building brand authority.

First, let's talk about choosing the right platforms. You don't need to be everywhere — you need to be where your audience is. LinkedIn is best for B2B and professional content. Instagram and TikTok dominate visual and short-form content. Twitter/X is great for thought leadership and real-time engagement. YouTube is the second largest search engine and perfect for educational content. Research where your target audience spends their time, and focus your energy on 2-3 platforms maximum.

Now let's discuss content pillars. Content pillars are 3-5 core themes that your brand consistently creates content around. For a digital marketing agency, pillars might be: SEO tips, social media strategies, case studies, industry trends, and behind-the-scenes content. Having defined pillars keeps you consistent and helps your audience know what to expect. Each pillar should provide value — educate, entertain, or inspire.

The content creation process matters. Use the 80/20 rule: 80% of your content should provide value (tips, education, entertainment), and 20% can be promotional. Batch-create content to stay consistent. Repurpose content across platforms — a blog post becomes a LinkedIn article, which becomes an Instagram carousel, which becomes a Twitter thread. This multiplies your output without multiplying your effort.

Let's talk about the algorithm. Every platform's algorithm prioritizes engagement. The more people interact with your content (likes, comments, shares, saves), the more the platform shows it to others. So how do you drive engagement? Ask questions. Use hooks in the first line. Create content that people want to save or share. Respond to every comment to boost engagement signals. Post when your audience is most active.

Engagement rate is your north star metric. It's calculated as (total engagements / total followers) × 100. A good engagement rate varies by platform, but generally 1-3% is average, 3-6% is good, and above 6% is excellent. Don't chase vanity metrics like follower count — 10,000 engaged followers are worth more than 100,000 passive ones.

Growth hacking tactics include: collaborating with other creators for cross-promotion, using trending audio and formats on short-form video platforms, hosting giveaways or challenges, leveraging user-generated content, and building a community through consistent interaction. The fastest growing accounts share one trait — they post consistently. Aim for daily posting on at least your primary platform.

Social proof is powerful. When new visitors see active engagement on your posts — comments, shares, testimonials — they're more likely to follow and trust you. Encourage your existing customers to share their experiences. Feature user-generated content. Show real results and case studies.

Analytics should drive your strategy. Track follower growth rate over time, engagement rate per post type, best performing content themes, optimal posting times, and click-through rates on links. Review your analytics weekly and double down on what works. If carousel posts get 3x more saves than single images, create more carousels.

Finally, remember that social media is social. It's not a broadcasting channel — it's a conversation. Respond to comments and DMs. Engage with your audience's content. Build genuine relationships. The brands that win on social media are the ones that feel human, not corporate.

To wrap up: choose your platforms strategically, define your content pillars, create value-first content consistently, optimize for engagement not vanity metrics, use data to iterate, and always stay genuinely social.
"""
    },
    {
        "title": "Marketing Analytics and KPIs That Matter",
        "topic": "Marketing Analytics",
        "youtube_id": "N5XVYra6v5Y",
        "fallback_transcript": """
Welcome to marketing analytics — the skill that separates gut-feeling marketers from data-driven ones. If you've been learning about marketing funnels, SEO, and social media, analytics is how you tie everything together and prove what's working.

Let's start with KPIs — Key Performance Indicators. A KPI is a measurable value that shows how effectively you're achieving your business objectives. The biggest mistake marketers make is tracking everything and understanding nothing. You need to identify the 3-5 KPIs that truly matter for your business goals.

Let me walk you through the most important marketing KPIs by category. First, acquisition KPIs. Customer Acquisition Cost, or CAC, is how much you spend to acquire one new customer. Calculate it by dividing total marketing spend by the number of new customers. If your CAC is $50, that means every new customer costs you $50 in marketing. Compare this against your customer lifetime value — if CLV is $500 and CAC is $50, you have a healthy 10:1 ratio. A good CLV to CAC ratio is at least 3:1.

Return on Investment, ROI, is the ultimate metric. It's calculated as (Revenue from Marketing - Cost of Marketing) / Cost of Marketing × 100. If you spent $1,000 on ads and generated $5,000 in revenue, your ROI is 400%. But be careful — attribution is tricky. Did the customer buy because of the ad, or would they have bought anyway?

That brings us to attribution models. First-touch attribution gives all credit to the first interaction. Last-touch gives credit to the final interaction before purchase. Multi-touch attribution distributes credit across all touchpoints. For example, a customer might discover you through a blog post (organic SEO), sign up for your newsletter (email), click a retargeting ad (paid), and then buy. Which channel gets the credit? Multi-touch attribution is most accurate but harder to implement.

Click-Through Rate, CTR, measures how often people click after seeing your content. Whether it's an ad, email, or search result, CTR tells you how compelling your messaging is. Average CTR for Google Ads is about 3-5% for search, and below 1% for display. For email marketing, 2-5% is typical.

Bounce rate tells you the percentage of visitors who leave your site after viewing only one page. A high bounce rate might mean your content doesn't match what visitors expected, your page loads too slowly, or your design isn't engaging. Aim for a bounce rate below 50% for most pages.

Conversion rate is arguably the most important funnel metric. It's the percentage of visitors who complete a desired action — making a purchase, signing up for a newsletter, downloading a guide. The average e-commerce conversion rate is 2-3%. If yours is below 1%, something is broken in your funnel.

Now let's talk about building a marketing dashboard. A good dashboard shows your top-level KPIs at a glance, allows drill-down into specific channels, compares current performance to previous periods, and highlights anomalies. Tools like Google Analytics, Google Data Studio, or platforms like HubSpot make this accessible.

The analytics workflow should be: measure, analyze, hypothesize, test, iterate. Don't just collect data — act on it. If your email open rate drops, test new subject lines. If one social media platform drives more conversions than others, shift budget there. If a landing page has high traffic but low conversion, A/B test the headline and call-to-action.

Cohort analysis is an advanced but powerful technique. Instead of looking at all users together, group them by when they were acquired. This reveals patterns like: customers acquired through SEO have 2x higher lifetime value than those from paid ads. This insight helps you allocate budget more effectively.

A word of warning about vanity metrics. Impressions, page views, and follower counts look impressive but don't directly drive business outcomes. Focus on metrics tied to revenue: CAC, CLV, conversion rate, ROI. If a metric doesn't help you make a decision, you probably don't need to track it.

To summarize: identify your key KPIs, build a dashboard you actually check, understand attribution, test and iterate based on data, and always tie metrics back to business outcomes. Data-driven marketing isn't about having the most data — it's about having the right data and acting on it.
"""
    },
]


def fetch_youtube_transcript(video_id: str) -> str | None:
    if not HAS_YT_API:
        return None
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join([entry["text"] for entry in transcript_list])
    except Exception as e:
        print(f"Could not fetch transcript for {video_id}: {e}")
        return None


def seed_videos():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check if videos already exist
    existing = cursor.execute("SELECT COUNT(*) FROM videos").fetchone()[0]
    if existing > 0:
        print(f"Database already has {existing} videos. Skipping seed.")
        conn.close()
        return

    for video in VIDEOS:
        # Try YouTube first, fall back to curated transcript
        transcript = fetch_youtube_transcript(video["youtube_id"])
        if not transcript:
            transcript = video["fallback_transcript"].strip()
            print(f"Using fallback transcript for: {video['title']}")
        else:
            print(f"Fetched YouTube transcript for: {video['title']}")

        cursor.execute(
            "INSERT INTO videos (title, topic, youtube_id, transcript) VALUES (?, ?, ?, ?)",
            (video["title"], video["topic"], video["youtube_id"], transcript),
        )

    conn.commit()
    print(f"Seeded {len(VIDEOS)} videos successfully.")
    conn.close()


if __name__ == "__main__":
    from database import init_db
    init_db()
    seed_videos()
