# URL-Shortener-Discord-Bot
A URL shortener with a Discord bot interface built using FastAPI, Redis for caching and DynamoDB for persistence.

##  Description
This project allows users to shorten any URL, request information about the number of clicks, and redirect to the original URL using a Discord bot. A shortened url has a time to live from one to thirty days. 

# Architecture
![components](img/components.png)

The architecture is based on an microservices architecture.  First, it includes a Discord bot service that interacts with the shortener service and the redirect service. 

The first one takes a global counter from Redis to create shortened URLs and saves them in DynamoDB. The second one redirects users based on the shortened URL ID. The long URL can be retrieved from Redis if it is visited frequently; otherwise, it is retrived from DynamoDB. Also, redirect service can provide information about the URL such as number of clicks and how many days are left before it expires.

![sequence](img/sequence.png)

The operational sequence begins with a POST request containing the long url and the number of days to live, sent from Discord bot to shortener service. The latter requests the next ID from Redis, generates the short id, and responds to the bot with the shorten URL. At the same time, it is saved in DyanmoDB.

At some point, users may want to access to the original destination URL. In that case, Discord bot sends a GET request containing the shortened URL ID to redirect service. First, it  tries to retrieve the long URL from Redis, but it may not be there. In that case, it will tries to retrueve it from DynamoDB which always contains the URL data. Once the redirect service has the long URL, it sends it to the Discord bot as a RedirectResponse and saves it in Redis for faster future requests.

# Design Decisions

- DynamoDB is used as the primary persistent storage because it provides high availability, automatic scaling, and low-latency access for key-value workloads such as URL lookups.

- Redis allows data to be fetched faster than always querying a database. In a high-demand scenario, many users may want a fast RedirectResponse for the same URL. 

- The first time a user resquest a redirection, it is fetched from DynamoDB and added to Redis. Therefore, the first redirection requests is slower than the subsequent ones. 

- A URL may not be accessed for a long time, so the data in Redis has a 24-hour TTL (time to live). If a user requests a redirection or information about a URL, the TTL is reset.

- URL clicks are stored in Redis each time a user accesses it. Therefore, every 10 clicks, DynamoDB is updated. In this way, database writes are reduced by up to 90%, only accessed on the first click and then every 10 clicks. However, if Redis goes down, the redirect service accesses and updates only the database on every click. In this case, when Redis comes back up, if user requests the number of clicks,it may not be updated until it reaches ten clicks. It prefers maximum availability over over strict consistency.

## Tech Stack
- Python (FastAPI)
- Redis
- DynamoDB
- Docker

## Installation

### 1) Enviroment Variables
The project requires several environment variables to run. Create a `.env` file in the project's root and add this variables. The Discord token is explained in step 2.

```sh
ALPHABET_SHUFFLED=
DISCORD_TOKEN=
LOGGER_FILENAME="app.log"

FASTAPI_PROTOCOL="http"
FASTAPI_IP="0.0.0.0"

REDIRECT_PROTOCOL="http"
REDIRECT_HOST="redirect_server"
REDIRECT_PORT="80"

SHORTER_PROTOCOL="http"
SHORTER_HOST="creator_api_service"
SHORTER_PORT="8001"

REDIS_HOST="redis"
REDIS_PORT="6379"

DYNAMO_PROTOCOL="http"
DYNAMO_PORT="8000"
DYNAMO_HOST="dynamodb"
DYNAMO_TABLE_NAME="url_mapping"

BASE_HOST=
AWS_REGION=
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
```

### 2) Getting the Discord Token from a Bot
Create a Discord application on the [Discord Developer Portal](https://discord.com/developers/applications). Then add the bot's permissions and obtain the token.


### 3) Run the services using Docker
There is a `docker-compose` file to bring up all the services. Just run:

```sh
docker-compose up --build
```

# Future Improvements

- URL ID customized: allows users to creates their own URL ID.

- Rate limiting: implentation of limits by user (User ID) and IP to prevent the excessed use of API and control DynamoDB operative costs. As an example: 10 URL max created per minute by user.
