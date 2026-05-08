#!/usr/bin/env python3
"""
Create content from manually fetched pages
Processes the fetched HTML content and creates the chara_content.json file
"""

import json
import re
from datetime import datetime
from typing import Dict, List
from bs4 import BeautifulSoup

def clean_text(text: str) -> str:
    """Clean and normalize text content"""
    if not text:
        return ""

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()

    # Remove common navigation and footer text
    noise_patterns = [
        r'Select Page',
        r'Cart\s+0\s+Sign In',
        r'My Account',
        r'Follow\s*-\s*Follow.*',
        r'First Name.*Last Name.*Email.*Subscribe',
        r'We respect your privacy.*',
        r'Success!',
        r'COPYRIGHT.*PRIVACY POLICY.*TERMS.*CONDITIONS',
        r'The Chara Project is a 501\(c\)3 nonprofit organization.*',
        r'To build confidence in studying the Bible on your own and with your neighbor',
        r'GETTING STARTED.*ABOUT CHARA.*Give Contact',
        r'Stay Updated!.*Subscribe'
    ]

    for pattern in noise_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE | re.DOTALL)

    return text.strip()

def extract_content_from_html(html: str, url: str, title: str = "") -> Dict:
    """Extract meaningful content from HTML"""
    soup = BeautifulSoup(html, 'html.parser')

    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.decompose()

    # Get main content
    main_content = soup.get_text()
    main_content = clean_text(main_content)

    # Extract specific sections
    sections = {}

    # Look for headings
    headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
    sections['headings'] = [h.get_text().strip() for h in headings if h.get_text().strip()]

    # Look for paragraphs
    paragraphs = soup.find_all('p')
    sections['paragraphs'] = [clean_text(p.get_text()) for p in paragraphs if p.get_text().strip()]

    # Look for list items
    lists = soup.find_all(['ul', 'ol'])
    list_content = []
    for ul in lists:
        items = [li.get_text().strip() for li in ul.find_all('li')]
        if items:
            list_content.extend(items)
    if list_content:
        sections['lists'] = list_content

    # Extract metadata
    metadata = {
        'url': url,
        'title': title,
        'headings_count': len(sections.get('headings', [])),
        'content_length': len(main_content),
        'paragraphs_count': len([p for p in sections.get('paragraphs', []) if len(p) > 20])
    }

    return {
        'title': title,
        'content': main_content,
        'sections': sections,
        'metadata': metadata
    }

def create_content_data():
    """Create the content data from manually fetched pages"""

    # Manually fetched content - this would be the HTML from the fetch tool
    fetched_content = {
        "https://www.thecharaproject.com/": {
            "title": "The Chara Project",
            "html": """Discover the Bible's Message

LISTEN TO OUR PODCAST

Learn How to Study the Bible

Get started with the CHARA Bible Study Guide that helps you know what questions to ask when studying the Bible.GET PRINTABLE GUIDE

Join the Chara Project Podcast as our team helps equip you to understand and study the Bible on your own and with your neighbor.LISTEN TO OUR PODCAST

Study the Bible with your Neighbor

Access the Neighbor Guide to be equipped to enter into conversations with people that believe differently than you.GET PRINTABLE GUIDE

Chara Connection

Get connected to  the latest podcasts, events, and tips to help you build confidence in studying the Bible on your own and with your neighbor.CHARA CONNECTION

Layout of the Bible

Layout of the Bible Layout of the Bible Understanding the Bible can be daunting. We often look up books of the Bible from the Table of Contents, but may not understand how those books fit into the bigger story of the Bible. Well, this is the place for you! But what if...Read More

New Podcast | What is the Bible?

Join the Chara Project team as they unpack the Bible's purpose, its layout, and what story it tells. Along the way, the team will discuss how the Bible isn't one book, but 66 books broken into two parts – the Old and New Testaments, and how it tells the story of God's love for us.Read More

Featured Products

VIEW ALL PRODUCTS

Chara Bible Study Guide

Chara Bible Study Guide Bookmark

Studying Jonah Bible Study

3-Week Loving Your Neighbor Bible Study

How to Study the Bible

LEARN MORE

How to Pick a Bible Translation

BIBLE TRANSLATIONS

Chara Article Library

ARTICLES ON THE BIBLE

Stay Updated!

Don't miss out on the latest resources and updates from The Chara Project when you subscribe today!

We respect your privacy. We don't spam. We don't sell your information. Your email address will only ever be used by The Chara Project.

To build confidence in studying the Bible on your own and with your neighbor"""
        },

        "https://www.thecharaproject.com/content": {
            "title": "Chara Article Library",
            "html": """Chara Article Library

Check out these free resources in the CHARA Article Library – made with you in mind as you uncover the JOY that comes from studying the Bible.

What is the Bible?

Get an introduction to the Bible – what it is, how we got it, and what purpose it serves. READ ARTICLE

Using A Study Bible

Learn what a study Bible is and how to use one to better make sense of the Bible.READ ARTICLE

How To Choose A Bible Translation

Understand different Bible translations, why we have them, and advantages of each version.READ ARTICLE

Layout Of The Bible

Understand how the Bible is organized and connect the Table of Contents to the story of the Bible.READ ARTICLE

The Bible's Unified Story

See how the unified story of the Bible unfolds from Genesis to Revelation.READ ARTICLE

Connecting The Old & New Testament

See how the Old Testament story is ultimately fulfilled through Jesus in the New Testament. READ ARTICLE

Chronological Order Of The Bible

See the books of the Old and New Testament ordered chronologically.READ ARTICLE

How To Study The Bible

Leverage the CHARA Bible Study Guide to learn how to study the Bible and to use as a guide in any Bible study. READ ARTICLE

Authors Of The Bible

Get to know the main authors of the 66 books of the Old and New Testament. READ ARTICLE

Understanding Literary Styles

Learn about the 9 distinct writing styles in the Bible.READ ARTICLE

Parables Of The Bible

Access a list of parables spoken by Jesus in the Bible.READ ARTICLE

New To The Bible. Where To Start?

Top Tips to Getting Started with the BibleREAD ARTICLE

Chara Videos & Podcasts

Real conversations around what you can experience as you engage the Bible.ACCESS VIDEOS & PODCASTS

Bible Study: Where to Start

Tips on How to Approach Bible StudyREAD ARTICLE

Chara For Kids

Learn how to engage your kids in the Bible with 5 simple steps.READ ARTICLE"""
        },

        "https://www.thecharaproject.com/charaguide": {
            "title": "How to Study the Bible - The Chara Bible Study Guide",
            "html": """How to Study the Bible

The Chara Bible Study Guide

GET THE PRINTABLE GUIDE

God's Word is meant to be understood.

It was understood by the original audience in its day and we believe the Bible can make sense to us today.

But sometimes reading the Bible can be intimidating and we don't always agree on how to interpret and apply its message. That's what The Chara Project team experienced as we began studying the Bible with people from differing beliefs. The more we dove into something called hermeneutics (how to study and apply the Bible), we were both fascinated and overwhelmed. We wanted to equip ourselves and our neighbors to learn how to read and study the Bible, but at times it felt like too much. This is what birthed The Chara Project's mission: to build confidence in studying the Bible on your own and with a neighbor.

It is also why we developed the CHARA Bible Study Guide – to help you learn how to study and understand the Bible in your personal or group Bible study.

The Chara Bible Study Guide is for everyone.

Because we want to teach you HOW to think, not tell you WHAT to think, the CHARA Bible Study Guide can be used by anyone, regardless of your faith background or Biblical knowledge. This guide will help you identify what biases and assumptions you bring to the Biblical text (we all have them!) and teach you to read the Bible on its own terms.

It is our prayer, that by using this resource, you'll be equipped to read the Bible's Context, understand the History and culture of its day, the Author's purpose & style, and Research the original language before we Apply it to our lives.

Learn How to Study the Bible

You can use the CHARA Bible Study Guide to learn how to study and understand the Bible, by discovering what questions to ask when studying the Bible and how to stay focused on the original intended meaning of the text. Just follow this simple-to-remember CHARA acronym – we even provide specific questions to ask for each.

Context – Understand the text surrounding the passage

History – Understand the history and culture of the ancient world

Author – Understand the author's purpose and their style of writing

Research – Dig deeper through word and translation study

Apply – Identify how you can apply this passage to your life

How to Use Chara

2 Simple Steps

Use the CHARA Bible Study Guide on its own as your go-to guide for personal or group Bible study, or it can be used as a supplement to an existing guided Bible study.

1. CHOOSE WHAT TO STUDY

Use for any size passage – The CHARA Bible Study Guide can be used to study a single verse, passage, chapter or more!

2. CHOOSE WHICH CHARA QUESTIONS TO ASK FROM THE GUIDE

It's not a checklist – Not every question from this guide will apply to every passage. Pick out a handful of CHARA questions that will help unlock the original message and meaning. Just note the Key Principles to ensure Biblical accuracy.

Hop around – You don't have to ask questions in the same order of C-H-A-R-A. Mix it up and go in any order that makes sense to guide you through the passage."""
        },

        "https://www.thecharaproject.com/neighbor": {
            "title": "How to Engage Your Neighbor in Bible Study",
            "html": """How to Engage Your Neighbor in Bible Study

The Neighbor Guide

GET THE PRINTABLE GUIDE

Trust us, it's worth it.

There are people interested in exploring the Bible who don't share your beliefs. They may not share your faith background, political views, or lifestyle. They may even exist inside your church, or in your home. In fact, 71% of Americans express some curiosity to know more about the Bible. We call these people our neighbors.

We believe that we should be open to exploring the Bible together with them. Yet, it seems a trend has crept in, that to study the Bible together we must already agree about what it says – that only like-minded people can be in the room. Why is it that we hold back from entering into Bible study with our neighbors?

How Do We Love Our Neighbor?

In the parable of the Good Samaritan (Luke 10:25-37), Jesus challenges His followers, then and today, to reconsider who their neighbor is and how to love them well, regardless of their differences.

We can love God and love our neighbor well when we study the Bible together – no matter where they are in their faith journey.

Why Study the Bible with Your Neighbor?

We have experienced great joy opening our Bibles and learning alongside our neighbors. It's not quite like any other Bible study we've been in. We've gained community and accountability, as one would with any Bible study, but it's also been uniquely challenging, purposeful, and rewarding. When doing Bible study with your neighbor you can expect to gain:

FRESH PERSPECTIVE

Groups with diversity in beliefs, age, worldviews, backgrounds, or experiences create rich and purposeful conversations. They also encourage everyone to take a fresh look at the message of the Bible and understand what they believe and why.

DESIRE TO GROW

Walking alongside others as the Bible comes to life for them can fuel a personal desire to better know and understand God's Word ourselves. It's this journey that helps all of us find joy and hope in Jesus.

BIBLICAL LITERACY

Studying the Bible with people who bring different interpretations and applications to the same text challenges us to learn how to truly study the Bible on our own. We can begin to recognize our own biases and assumptions that we bring to the text and everyone is encouraged to learn how to study and read the Bible on its own terms.

DEEPENED RELATIONSHIPS

It's difficult to love someone you don't know. By engaging in relationships through Bible study and centering the conversation around Jesus, love for our neighbors will deepen as we begin to understand them better.

Getting Started

Before Engaging Your Neighbor in Bible Study

Entering into faith conversations and Bible study with people who don't share your beliefs should be handled with care. We realize this may look different for everyone.

10 Tips to Engage Your Neighbor

How to Build a Relationship with Your Neighbor Around the Bible"""
        },

        "https://www.thecharaproject.com/videos-podcasts": {
            "title": "Videos & Podcasts",
            "html": """Join the Chara Project Podcast as our team helps equip you to understand and study the Bible on your own and with your neighbor.

Subscribe and tune in to our podcast on YouTube or on most any podcasting site like Apple Podcasts, Spotify, or Amazon Music.

Latest Episodes

BIBLE IMPACT STORIES | EPISODE 117

What is the Bible? This is a question many ask, as the Bible is a pretty large book that can feel overwhelming at first glance. Join the Chara Project team as they unpack the Bible's purpose, its layout, and what story it tells. Along the way, the team will discuss how the Bible isn't one book, but 66 books broken into two parts – the Old and New Testaments, and how it tells the story of God's love for us.

BIBLE IMPACT STORIES | EPISODE 117

Join the Chara Project team as they interview long-time friend Lynfield Hines, a pastor for more than twenty years. Driven by a deep family legacy of faith, Lynfield shares how he encountered Jesus at seven, lead Bible studies on the playground in junior high, and through it all, approached the Bible with curiosity and passion.

BIBLE IMPACT STORIES | EPISODE 116

Join the Chara Project team as they interview Bruce Juhlin, a long-time friend and board member of The Chara Project. Bruce shares his unique journey of coming to faith in Jesus before engaging with the Bible, marked by a challenging religious upbringing and a tragic loss as a teenager.

Featured Podcast Series

STUDYING JONAH

Have you ever wanted to study Jonah, but didn't know where to start? While Jonah is one of the 17 prophecy books in the Old Testament, it reads differently from the others. It tells a narrative story of a reluctant servant who was pursued by a relentless God.

HOW TO STUDY LITERARY STYLES OF THE BIBLE

As we study the Bible, we see that the authors used a variety of literary styles to communicate to people in a way they would understand. In fact, there are 9 major literary styles found in the Bible, including Law, Narrative, Poetry, Wisdom, Prophecy, Gospels, Parables, Letters, and Apocalyptic.

LOVING YOUR NEIGHBOR

Sometimes engaging your neighbor can feel intimidating – especially if it's around the Bible. What does loving my neighbor look like in practice? Who really is my neighbor? Jesus was the master at engaging with people in a meaningful way, and we can learn a lot from Him and His interactions with others.

Corresponding Bible Studies

Enjoy Bible study guides that correspond with our videos and podcasts! Created as bible studies for you to use on your own, or in a group."""
        },

        "https://www.thecharaproject.com/bible-studies": {
            "title": "Bible Studies & Devotionals",
            "html": """Bible Studies & Devotionals

Check out these Bible studies and devotionals – made with you in mind as you uncover the JOY that comes from studying the Bible.

Bibles Studies

At the Chara Project, we create Bible Studies for anyone interested in exploring what the Bible really says. We equip people to discover the intended meaning of the Bible – hearing its message the way the original audience would have heard it – and that's exactly what you can expect with all our studies.

CHARA in Action Bible Studies

30+ Bible Studies on Individual Bible Passages

Studying Jonah Bible Study

4-Week Bible Study to Discover the Message of Jonah

Loving Your Neighbor Bible Study

3-Week Bible Study on the Teachings of Christ on How to Love Well

The Parables Bible Study

13-Week Bible Study on the Teachings of Christ

The Upper Room Bible Study

6-Week Bible Study on the Final Teachings of Christ in John 13-17

Finding Joy Bible Study

3-Week Bible Study on How to Find True Joy

Everyday CHARA Bible Study

5-Week Bible Study on How to Study the Bible

Devotionals & Reading Plans

Hope Has Come Christmas Devotional Cards

A 12-Day Journey through the Christmas story

A Heart of Wisdom

A Guide to Studying Wisdom Literature to help make sense of Job, Proverbs & Ecclesiastes

Finding Joy Reading Plan

3-Day Devotional & Reading Plan on How to Find True Joy

The Upper Room Reading Plan

6-Day Devotional & Reading Plan on the Final Teachings of Christ in John 13-17

The Parables Reading Plan

13-Day Devotional & Reading Plan of Parables Told by Jesus.

10 Minutes to Joy

5-Day Devotional & Reading Plan on Psalm 16

10 Minutes to Overcoming Anxiety

5-Day Devotional & Reading Plan on Worry

10 Minutes to Rest

5-Day Devotional & Reading Plan on Finding Rest

The Beginning

45-Day Reading Plan Through the Books of Genesis & Exodus

Jesus' Life

20-Day Reading Plan Through the Book of Luke

The Early Church

25-Day Reading Plan Through the Book of Acts

Living for Christ

20-Day Reading Plan Through the Books of Galatians, Ephesians, Philippians & Colossians

Where to Start: First 30 Days

Your First 30-Days in the Bible with Devotionals Through the Book of John."""
        },

        "https://www.thecharaproject.com/purpose": {
            "title": "Our Purpose",
            "html": """Our Purpose

To build confidence in studying the Bible on your own & with your neighbor

Our Mission

To build confidence in studying the Bible on your own & with your neighbor.

All of us have some kind of relationship with the Bible. No matter where you are in your journey, it's possible to find JOY through the Bible. And that's our desire. The Greek word for JOY in Biblical text is Chara (pronounced khar-ah) and we believe the joy-filled message of the Bible is for everyone. Here at The Chara Project, we are on a quest for us to all find JOY through the Bible.

In Luke 10:27, we see the two greatest commandments:

"'Love the Lord your God with all your heart and with all your soul and with all your strength and with all your mind'; and, 'Love your neighbor as yourself.'"

It's difficult to love someone you don't know.

When we engage God in His Word and learn how to study the Bible, we get to know God, His character, and His heart for others. As our relationship and love for God deepens, it outpours onto the relationships with our neighbors.

And who is our neighbor? Jesus goes on in Luke 10 to tell the parable of the good samaritan, helping us realize that everyone we come in contact with is our neighbor – regardless of differences.

This remarkable journey birthed The Chara Project and it's our mission to build confidence in studying the Bible on your own and with your neighbor.

It is our ultimate hope to create a world where anyone can explore the Bible, grow in their Biblical understanding, and build relationships around the Bible with those who might believe differently than you.

Who We Are

A safe place for anyone to explore the Bible

The Chara Project helps build your confidence in studying the Bible on your own and with your neighbor.

If you have a desire to learn how to study the Bible, this is the place for you.

If you have a desire to engage in Bible study with your neighbors, even those with differing beliefs, this is also the place for you.

We believe…

In creating a loving, encouraging, and safe environment to explore and study the Bible.

The Bible should be approachable and hopeful, not overwhelming or confusing.

You don't have to be a Bible scholar in order to understand it.

It's possible to study the Bible with people with different beliefs.

Engaging a neighbor in Bible study can build relationships, challenge perspectives, and strengthen everyone's Biblical understanding.

What We Do

We offer resources and teaching that help you learn how to explore and study the Bible on your own and with your neighbor.

RESOURCES

Simple Biblical Resources: Access the CHARA Bible Study Guide, articles, and online or printable Bible studies; all created to help you learn how to study the Bible on your own and with your neighbor. Studies are accompanied by videos or podcasts.

Neighbor Resources: Access the Neighbor Guide, including tips on how to lead a Bible study group and engage your neighbor in Bible study.

Study Bibles: We believe a good study Bible is one of the best tools for helping you understand and make sense of the Bible, which is why we make recommendations for our favorite Study Bibles, but also have a Request a Study Bible program for those who don't have access to one or can't afford one.

TEACHING

Live Speaking/Workshops: Check out our upcoming events. We host our own and also bring our team on the road for those who want us to visit their community for speaking engagements and workshops.

Videos/Podcasts: We have real conversations around what you can experience as you engage the Bible on your own and with a neighbor–available on YouTube or any podcasting site.

Bible Coaching: Work with one of our seasoned Bible Study coaches to ask questions you have as you dive into the Bible on your own or with others."""
        },

        "https://www.thecharaproject.com/team": {
            "title": "Meet The Team",
            "html": """Meet The Team

Stepping out of our comfort zone

It was an opportunity that none of us could have orchestrated on our own. We were asked to study the Bible with people outside our faith tradition, which was something we had never done before. Stepping out of our comfort zone more than 10 years ago, we said yes… and our lives have never been the same!

Over the years, we deepened our own understanding of how to study the Bible as we have seen a desire from our neighbors to explore and understand the Bible. By engaging our neighbors in Bible study, our relationships have deepened. Our understanding of the Bible has been strengthened. And the clarity of the gospel and hope that Jesus brings has never given us more joy.

This is the heartbeat behind The Chara Project's mission: To build confidence in studying the Bible on your own and with your neighbor.

Co-Founders

HEATHER ERICKSON

CO-FOUNDER/CHIEF EXECUTIVE OFFICER/BOARD MEMBER

More about Heather

Heather loves Jesus, leading worship, and eating any food with carbs.

As a Biblical literacy advocate, she has a passion for people to know how to read and understand the Bible.

Heather is a teacher, writer, worship leader, and mentor. Her sweet spot is helping people understand, and she gets great joy when she can help make the Bible accessible and relevant for others.

She earned her Bible and Communications degrees from the University of Northwestern-St. Paul. Heather is married with two kids living in Utah. When she's not at her full-time corporate job or teaching people about the Bible, she's playing backyard baseball with her family or sleeping.

SARAH WEST

CO-FOUNDER/CHIEF PRODUCT OFFICER/BOARD MEMBER

More about Sarah

Sarah loves cooking, reading and being outdoors with her husband and three sons.

She is a passionate community builder and student of God's Word. While earning a Business degree from the University of Oregon, Sarah met her husband, a student at Western Seminary. They then moved to Utah, and she has been studying the Bible extensively for more than 17 years.

Sarah has led Bible studies in her community with people across varying faith backgrounds. You can most often find Sarah hosting women around her kitchen table, talking about real-life issues and the love of Jesus.

Through teaching, speaking and writing, Sarah hopes to encourage every-day people to take a fresh look at the Bible and desires that they find joy and hope in Jesus.

JENNY HOLZKNECHT HOWELL

CO-FOUNDER

More about Jenny

Jenny is a lover of people and hopeful words. She has been serving families in ministry for 20 years.

She gets to be the coffee consuming, creation loving, homeschool Mom to 5 kids. Jenny graduated from Toccoa Falls College with a B.A. in Education + a 30 course hour Bible & Theology certificate from the Evangelical Training Association.

You'll find Jenny teaching and speaking Biblical truth, seasoned with real life story telling, for MOPS groups and Women's Ministries. Jenny writes at jennyhowell.com, Lifeway Christian Resources, and has been featured at (in)courage, The MOPS blog, For Every Mom, and others.

She finds great joy in helping people understand the Bible! She is in the process of writing her first book.

Independent Board Members

HALLY HANSSEN

BRUCE JUHLIN

CHRISTY TROST"""
        },

        "https://www.thecharaproject.com/recommended": {
            "title": "Recommended Resources",
            "html": """Recommended Resources

Our Favorite Bibles and Biblical Resources

Want to know what Bibles, books and Biblical resources we use in our personal study? Check out these resources that are our favorites.

Free Resources

YOUVERSION BIBLE APP

Access to multiple versions of the Bible and reading plans.

BIBLE GATEWAY

Website hosting more than 200 versions of the Bible.

THE BIBLE PROJECT

Videos to help people experience the Bible as a unified story.

THE BIBLE RECAP

1-Year Chronological Bible Reading plan & podcast

BIBLE HUB

Website that features multiply versions of the Bible, plus Greek and Hebrew study tools, plus concordances, commentaries, and dictionaries.

BLUE LETTER BIBLE

Website that features Greek and Hebrew study tools, plus additional resources for Bible study.

OLIVE TREE BIBLE SOFTWARE

Biblical software and mobile apps for easy access to Bible versions and Bible study tools

LOGOS BIBLE SOFTWARE

Website and downloadable phone app that features Greek and Hebrew study tools, plus additional resources for Bible study.

BIBLES (BY TRANSLATION)

We've listed some of our favorite Bibles below, by translation.

Christian Standard Bible (CSB)

The CSB strikes a good balance between a word-for-word and thought-for-thought translation. Readable, yet remains close to the original language and structure.

CSB STUDY BIBLE

INCLUDES: The complete text of the scripture in the CSB translation PLUS 15,000 verse-by-verse study notes, 350+ word studies, 66 book introductions, maps, charts, timelines, articles, and a concordance, plus robust cross references.

English Standard Version (ESV)

The ESV trends toward more word-for-word (literal) in translation as it's focused on following the grammar structure of the original language as much as possible.

ESV WOMEN'S STUDY BIBLE

INCLUDES: The complete text of the scripture in the ESV translation PLUS 12,000+ verse-by-verse study notes, 350+ scripture sidebars, 66 book introductions, Bible character profiles, maps, a concordance, robust cross references, plus articles geared toward women.

New International Version (NIV)

Currently one of the most popular English translations of the Bible, the NIV strikes a good balance between a word-for-word and thought-for-thought translation.

NIV STUDY BIBLE

INCLUDES: The complete text of the scripture in the NIV translation PLUS 21,000 verse-by-verse study notes, 66 book introductions, maps, charts, illustrations, articles, a concordance, and robust cross references.

New Living Translation (NLT)

One of the easiest Bible translations to read, the NLT focuses more on the thought behind the text, rather than the exact words used in the original transcripts.

NLT LIFE APPLICATION BIBLE

INCLUDES: The complete text of the scripture in the NLT translation PLUS 10,000 life application study notes, 66 book introductions, Bible character profiles, maps, charts, timelines, a concordance, and cross references.

BIBLICAL RESOURCES: COMMENTARIES, CONCORDANCES, & MORE

The Moody Bible Commentary

Wiersbe Bible Commentary 2 Vol Set

Bible Knowledge Commentary (2 Volume Set)

Vine's Complete Expository Dictionary of Old and New Testament Words

The IVP Bible Background Commentary: Old Testament

The IVP Bible Background Commentary: New Testament

The New Strong's Expanded Exhaustive Concordance of the Bible

Zondervan Illustrated Bible Dictionary

BOOKS & BIBLE STUDIES

Seamless: Understanding the Bible as One Complete Story

The Bible Recap: A One-Year Guide to Reading and Understanding the Entire Bible

The Jesus Storybook Bible: Every Story Whispers His Name

The Action Bible

Misreading Scripture with Western Eyes: Removing Cultural Blinders to Better Understand the Bible

How to Read the Bible for All Its Worth: Fourth Edition"""
        }
    }

    content_data = []
    current_time = datetime.now()

    for url, page_info in fetched_content.items():
        try:
            extracted = extract_content_from_html(page_info["html"], url, page_info["title"])

            # Skip if content is too short
            if len(extracted['content']) < 50:
                print(f"Skipping {url} - content too short")
                continue

            content_data.append({
                'url': url,
                'title': extracted['title'],
                'content': extracted['content'],
                'metadata': extracted['metadata'],
                'scraped_at': current_time.isoformat()
            })

            print(f"Processed: {extracted['title']} ({len(extracted['content'])} chars)")

        except Exception as e:
            print(f"Error processing {url}: {str(e)}")

    return content_data

def main():
    """Main function to create the content file"""
    print("Creating fresh content from fetched pages...")

    content_data = create_content_data()

    # Save to JSON file
    with open('chara_content.json', 'w', encoding='utf-8') as f:
        json.dump(content_data, f, indent=2, ensure_ascii=False)

    print(f"\nContent Creation Complete!")
    print(f"Saved {len(content_data)} pages to chara_content.json")

    # Print summary
    print(f"\nContent Summary:")
    for page in content_data:
        print(f"  - {page['title']} ({len(page['content'])} chars)")

if __name__ == "__main__":
    main()
