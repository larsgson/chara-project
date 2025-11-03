#!/usr/bin/env python3
"""
Update chara_content.json with freshly fetched content
"""

import json
from datetime import datetime

# Fetched content from WebFetch tool
fetched_content = {
    "https://www.thecharaproject.com/": """The Chara Project - Study the Bible with Confidence

The Chara Project is a nonprofit dedicated to biblical study, helping people study the Bible with confidence. Through the CHARA method (Context, History, Author, Research, Apply), we provide free guides, podcasts, devotionals, and resources.

Discover how to study the Bible clearly and with joy. Free guides, podcasts, and tools to help you grow in Scripture and share it with others.""",

    "https://www.thecharaproject.com/charaguide": """How to Study the Bible - The CHARA Bible Study Guide

The Chara Project is a nonprofit organization dedicated to helping people study Scripture with confidence. Their primary educational tool is the CHARA Bible Study Guide, which breaks down biblical study into five key components.

The CHARA Method:

God's Word is meant to be understood. The organization teaches a systematic approach using the acronym C.H.A.R.A.:

- Context: Understand the surrounding text
- History: Grasp the ancient world's historical and cultural backdrop
- Author: Recognize the writer's purpose and style
- Research: Conduct word and translation investigations
- Apply: Determine how passages relate to your life

Key Philosophy:

The team prioritizes teaching HOW to think, not tell you WHAT to think. Their guide accommodates all faith backgrounds and biblical knowledge levels by helping readers identify personal biases before interpreting Scripture.

Practical Use:

The guide functions flexibly—users can study single verses through entire chapters and select relevant questions rather than using a rigid checklist. Questions can be addressed in any order, and as users develop familiarity, these analytical approaches become second nature.

The Chara Project operates as a 501(c)(3) nonprofit (EIN: 84-3819978) and offers free resources alongside paid products, including podcasts, devotionals, and Bible studies.""",

    "https://www.thecharaproject.com/neighbor": """How to Engage Your Neighbor in Bible Study

This page from The Chara Project website focuses on engaging neighbors in biblical study.

Organization: The Chara Project
Mission: The Chara Project is a nonprofit dedicated to helping people study the Bible with confidence through the CHARA method (Context, History, Author, Research, Apply)
Services: Free guides, podcasts, devotionals, and resources for Scripture study

The page emphasizes discovering the Bible's message with your neighbor and provides guidance on engaging in meaningful biblical conversations across different faith backgrounds.""",

    "https://www.thecharaproject.com/content": """Chara Article Library

The Chara Article Library is a collection of resources from The Chara Project website.

The Chara Project is a nonprofit dedicated to helping people study the Bible with confidence. The organization offers resources using the CHARA method: Context, History, Author, Research, and Apply.

Available Resources:
- Free guides
- Podcasts
- Devotionals
- Educational materials for Scripture study

The site tagline emphasizes: Discover the Bible's Message With Your Neighbor

The organization maintains active social media accounts on Facebook, Twitter (X), Instagram, TikTok, and YouTube.""",

    "https://www.thecharaproject.com/videos-podcasts": """The Chara Project Podcast & Videos

Join the Chara Project Podcast as our team helps equip you to understand and study the Bible on your own and with your neighbor.

The podcast is available on multiple platforms including YouTube, Apple Podcasts, Spotify, and Amazon Music.

Latest Episodes:

Episode 120: How to (Carefully) Leverage AI for Bible Study
Explores safe and effective ways to use artificial intelligence tools like ChatGPT to enhance Bible engagement while avoiding pitfalls.

Episode 119: How We Got the Bible
Addresses common questions about the Bible's origins, preservation, and why the current 66 books were selected.

Episode 118: What Is the Bible?
Unpacks the Bible's purpose and layout, explaining it as 66 books across two testaments telling the story of God's love.

Featured Series:

- Bible Impact Stories: Features interviews with people sharing how Scripture has impacted their faith journeys
- Studying Jonah: Explores the unique narrative structure of the prophecy book
- Literary Styles of the Bible: Examines the nine major literary styles found in Scripture
- Loving Your Neighbor: Focuses on meaningful engagement with others following Jesus's example

Companion Resources:
Corresponding Bible study guides accompany videos and podcasts for personal or group use.""",

    "https://www.thecharaproject.com/bible-studies": """Bible Studies & Devotionals from The Chara Project

The Chara Project offers comprehensive Bible study resources designed to help people study the Bible with confidence through their CHARA method (Context, History, Author, Research, Apply).

Bible Studies:

CHARA in Action Bible Studies: Over 30 individual studies on specific Bible passages using their signature methodology.

Studying Jonah Bible Study: A 4-week exploration focused on discovering the message and themes within the book of Jonah.

Loving Your Neighbor Bible Study: 3-Week Bible Study examining Christ's teachings on compassionate relationships.

The Parables Bible Study: A 13-week comprehensive study of Jesus's parable teachings and their spiritual significance.

The Upper Room Bible Study: Six weeks exploring Christ's final teachings found in John chapters 13-17.

Finding Joy Bible Study: A three-week study investigating biblical approaches to discovering authentic joy.

Everyday CHARA Bible Study: A five-week introduction to the CHARA Bible study methodology itself.

Devotionals & Reading Plans:

The organization provides shorter resources including:
- 12-day Christmas devotional
- 3-5 day focused devotionals on topics like joy, anxiety, and rest
- Extended reading plans (20-45 days) through books like Luke, Acts, and Genesis

All materials emphasize understanding Scripture clear and approachable for individuals and groups.""",

    "https://www.thecharaproject.com/purpose": """The Chara Project: Purpose, Mission, and Vision

Purpose: To build confidence in studying the Bible on your own and with your neighbor.

Mission: The organization aims to help people explore Scripture with greater assurance. Their approach emphasizes that it's possible to study the Bible with people with different beliefs, recognizing the value in diverse perspectives during biblical exploration.

Core Philosophy:
The Chara Project centers on the Greek word chara (joy) and Luke 10:27's dual commandment to love God and neighbor. They believe understanding God's Word deepens one's ability to engage meaningfully with others, regardless of faith differences.

Key Beliefs:
- The Bible should be approachable and hopeful, not overwhelming
- You don't need advanced scholarship to understand Scripture
- Bible study can strengthen relationships across different belief systems
- Everyone deserves a safe, compassionate environment for exploration

Primary Methodology:
The CHARA Bible Study Guide uses an acronym (Context, History, Author, Research, Apply) to teach people how to interpret Scripture on its original terms rather than imposing modern assumptions—making it ideal for both individual study and interfaith group discussions.

What They Offer:
- Free guides, podcasts, and devotionals
- Bible studies with accompanying videos
- Speaking events and workshops
- One-on-one Bible coaching services""",

    "https://www.thecharaproject.com/team": """The Chara Project Team

Co-Founders:

Heather Erickson - Chief Executive Officer & Board Member
- Biblical literacy advocate passionate about helping people understand Scripture
- Background: Bible and Communications degrees from University of Northwestern-St. Paul
- Roles: Teacher, writer, worship leader, and mentor
- Personal: Married with two children in Utah

Sarah West - Chief Product Officer & Board Member
- Community builder and student of God's Word
- Background: Business degree from University of Oregon; 17+ years studying the Bible
- Has led Bible studies across varying faith backgrounds
- Personal: Married with three sons; enjoys cooking, reading, and outdoor activities

Jenny Holzknecht Howell - Co-Founder
- 20 years of ministry service to families
- Background: B.A. in Education from Toccoa Falls College; Bible & Theology certificate from Evangelical Training Association
- Activities: Teaching, speaking, and writing; contributes to Lifeway Christian Resources and other platforms
- Personal: Homeschool mother of five children

Independent Board Members:
- Hally Hanssen
- Bruce Juhlin
- Christy Trost

The organization emphasizes that stepping out of our comfort zone more than 10 years ago led to deepened Bible understanding through community engagement.""",

    "https://www.thecharaproject.com/recommended": """The Chara Project: Recommended Resources

Free Resources:

The Chara Project curates several free Bible study tools:

- YouVersion Bible App: Access to multiple versions of the Bible and reading plans
- Bible Gateway: Website hosting more than 200 versions of the Bible
- The Bible Project: Videos to help people experience the Bible as a unified story
- The Bible Recap: 1-Year Chronological Bible Reading plan & podcast
- Bible Hub: Features multiple Bible versions plus Greek/Hebrew study tools
- Blue Letter Bible: Offers language study tools and research resources
- Olive Tree Bible Software: Biblical apps for mobile and desktop access
- Logos Bible Software: Website and downloadable phone app that features Greek and Hebrew study tools

Study Bibles by Translation:

The organization recommends study editions across multiple translations including Christian Standard Bible, English Standard Version, New International Version, New Living Translation, New King James Version, and The Message, each with varying levels of study notes and commentary.

Biblical Reference Materials:

Recommended commentaries and resources include:
- The Moody Bible Commentary
- Wiersbe Bible Commentary
- Bible Knowledge Commentary
- Vine's Complete Expository Dictionary
- IVP Bible Background Commentaries (Old and New Testament)
- Strong's Exhaustive Concordance
- Zondervan Illustrated Bible Dictionary

Books & Studies:

Featured titles include works on biblical narrative, reading strategies, and cultural context for understanding Scripture more deeply."""
}


def create_content_json():
    """Create the chara_content.json file from fetched content"""
    content_data = []
    
    for url, content in fetched_content.items():
        # Extract title from first line
        lines = content.strip().split('\n')
        title = lines[0] if lines else url
        
        # Create page content entry
        page_entry = {
            'url': url,
            'title': title,
            'content': content,
            'metadata': {
                'url': url,
                'title': title,
                'content_length': len(content),
                'scraped_at': datetime.now().isoformat()
            },
            'scraped_at': datetime.now().isoformat()
        }
        
        content_data.append(page_entry)
    
    # Save to file
    with open('chara_content.json', 'w', encoding='utf-8') as f:
        json.dump(content_data, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Created chara_content.json with {len(content_data)} pages")
    print(f"✓ Total content: {sum(len(p['content']) for p in content_data)} characters")
    
    # Print summary
    print("\nPages included:")
    for i, page in enumerate(content_data, 1):
        print(f"  {i}. {page['title'][:60]}... ({len(page['content'])} chars)")


if __name__ == "__main__":
    create_content_json()
