# AI Content Agent - System Architecture

                     +----------------------+
                     |   News Sources       |
                     |----------------------|
                     | OpenAI Blog          |
                     | Anthropic Blog       |
                     | Google AI            |
                     | GitHub Trending      |
                     | Hugging Face         |
                     | RSS Feeds            |
                     | Product Hunt         |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     | News Collector       |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     | Duplicate Checker    |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     | AI Content Generator |
                     |----------------------|
                     | Summary              |
                     | Caption              |
                     | Hashtags             |
                     | Image Prompt         |
                     | Story                |
                     | Carousel             |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     | Database             |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     | Review Dashboard     |
                     |----------------------|
                     | Preview              |
                     | Edit                 |
                     | Approve              |
                     | Reject               |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     | Instagram Publisher  |
                     +----------------------+