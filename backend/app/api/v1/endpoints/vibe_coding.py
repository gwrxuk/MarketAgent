"""
Vibe Coding - AI-Assisted Agent Creation Endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
import json
import uuid

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.strategy import NodeType

router = APIRouter()


class VibePrompt(BaseModel):
    """User's natural language description of desired agent behavior"""
    prompt: str
    context: dict = {}  # Additional context (selected exchanges, assets, etc.)


class VibeResponse(BaseModel):
    """AI-generated agent configuration"""
    agent_name: str
    description: str
    suggested_nodes: List[dict]
    suggested_edges: List[dict]
    trading_pairs: List[str]
    exchanges: List[str]
    risk_settings: dict
    explanation: str
    confidence: float


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class VibeChatRequest(BaseModel):
    messages: List[ChatMessage]
    current_workflow: dict = {}


# Prompt templates for AI
SYSTEM_PROMPT = """You are an expert trading strategy designer for MarketAgent, an autonomous AI trading platform.

Your job is to help users create trading agent strategies by understanding their goals and translating them into visual workflow configurations.

Available node types:
TRIGGERS:
- trigger_schedule: Execute on a time schedule (cron expression)
- trigger_price: Execute when price crosses a threshold
- trigger_sentiment: Execute based on social sentiment changes
- trigger_onchain: Execute based on on-chain events (whale movements, etc.)

DATA SOURCES:
- data_market: Get market data (price, volume, order book)
- data_sentiment: Get social sentiment analysis
- data_onchain: Get blockchain data
- data_technical: Get technical indicators

ANALYSIS:
- analysis_ai: Use AI to analyze data and make decisions
- analysis_indicator: Calculate technical indicators (RSI, MACD, etc.)

LOGIC:
- logic_condition: Branch based on conditions
- logic_delay: Wait before continuing

ACTIONS:
- action_buy: Execute a buy order
- action_sell: Execute a sell order
- action_dca: Dollar-cost averaging strategy
- action_stop_loss: Set stop loss
- action_take_profit: Set take profit

NOTIFICATIONS:
- notify_discord: Send Discord notification
- notify_telegram: Send Telegram notification

When designing strategies:
1. Always start with a trigger
2. Connect triggers to data sources or directly to actions
3. Use analysis nodes to process data before making decisions
4. Use logic nodes to branch based on conditions
5. End with actions or notifications

Respond with valid JSON containing:
- agent_name: A creative name for the agent
- description: Brief description of what the agent does
- suggested_nodes: Array of node configurations
- suggested_edges: Array of edge connections between nodes
- trading_pairs: Recommended trading pairs
- exchanges: Recommended exchanges
- risk_settings: Recommended risk parameters
- explanation: Human-readable explanation of the strategy
- confidence: 0-1 confidence in the recommendation
"""


def generate_node_id(prefix: str) -> str:
    """Generate a unique node ID"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


@router.post("/generate", response_model=VibeResponse)
async def generate_agent_from_prompt(
    vibe: VibePrompt,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate an agent configuration from natural language description"""
    try:
        from openai import OpenAI
        
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        user_prompt = f"""
User's request: {vibe.prompt}

Additional context:
{json.dumps(vibe.context, indent=2) if vibe.context else 'None provided'}

Please design a trading agent strategy that fulfills this request.
Return a complete JSON configuration for the agent.
"""
        
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        
        result = json.loads(response.choices[0].message.content)
        
        return VibeResponse(
            agent_name=result.get("agent_name", "AI Generated Agent"),
            description=result.get("description", ""),
            suggested_nodes=result.get("suggested_nodes", []),
            suggested_edges=result.get("suggested_edges", []),
            trading_pairs=result.get("trading_pairs", []),
            exchanges=result.get("exchanges", []),
            risk_settings=result.get("risk_settings", {}),
            explanation=result.get("explanation", ""),
            confidence=result.get("confidence", 0.7),
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI generation failed: {str(e)}"
        )


@router.post("/chat")
async def chat_with_vibe(
    request: VibeChatRequest,
    current_user: User = Depends(get_current_user),
):
    """Interactive chat for refining agent strategy"""
    try:
        from openai import OpenAI
        
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Build conversation history
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        # Add current workflow context if exists
        if request.current_workflow:
            messages.append({
                "role": "system",
                "content": f"Current workflow configuration:\n{json.dumps(request.current_workflow, indent=2)}"
            })
        
        # Add conversation history
        for msg in request.messages:
            messages.append({"role": msg.role, "content": msg.content})
        
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            temperature=0.7,
        )
        
        return {
            "response": response.choices[0].message.content,
            "suggestions": [],  # Could parse for actionable suggestions
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat failed: {str(e)}"
        )


@router.post("/suggest-improvements")
async def suggest_improvements(
    workflow: dict,
    current_user: User = Depends(get_current_user),
):
    """Analyze a workflow and suggest improvements"""
    try:
        from openai import OpenAI
        
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        prompt = f"""
Analyze this trading strategy workflow and suggest improvements:

{json.dumps(workflow, indent=2)}

Consider:
1. Risk management - is there proper stop loss/take profit?
2. Entry/exit conditions - are they well defined?
3. Data quality - are there enough data sources for informed decisions?
4. Notification - should the user be notified of important events?
5. Edge cases - what happens in volatile markets?

Provide specific, actionable suggestions in JSON format:
{{
    "issues": ["list of potential issues"],
    "suggestions": [
        {{
            "type": "add_node",
            "description": "what to add and why",
            "node_config": {{...}}
        }}
    ],
    "risk_score": 1-10,
    "overall_assessment": "brief assessment"
}}
"""
        
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a trading strategy risk analyst."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.5,
        )
        
        return json.loads(response.choices[0].message.content)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/explain-strategy")
async def explain_strategy(
    workflow: dict,
    current_user: User = Depends(get_current_user),
):
    """Generate a human-readable explanation of a strategy"""
    try:
        from openai import OpenAI
        
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        prompt = f"""
Explain this trading strategy in simple terms that a non-technical user can understand:

{json.dumps(workflow, indent=2)}

Include:
1. What triggers the strategy
2. What data it analyzes
3. How it makes decisions
4. What actions it takes
5. Risk management aspects

Keep it conversational and avoid jargon.
"""
        
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a friendly trading educator."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )
        
        return {"explanation": response.choices[0].message.content}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Explanation failed: {str(e)}"
        )


@router.get("/templates/quick-start")
async def get_quick_start_templates():
    """Get pre-built template ideas for quick start"""
    return {
        "templates": [
            {
                "id": "dca-btc",
                "name": "Bitcoin DCA Bot",
                "description": "Simple daily dollar-cost averaging into Bitcoin",
                "prompt": "Create a simple DCA bot that buys $100 of Bitcoin every day",
                "difficulty": "beginner",
                "category": "dca",
            },
            {
                "id": "sentiment-trader",
                "name": "Sentiment Trader",
                "description": "Trade based on social media sentiment shifts",
                "prompt": "Create an agent that monitors Twitter sentiment for Ethereum and buys when sentiment turns extremely bullish",
                "difficulty": "intermediate",
                "category": "sentiment",
            },
            {
                "id": "whale-watcher",
                "name": "Whale Watcher",
                "description": "Follow large wallet movements on-chain",
                "prompt": "Create an agent that watches for large wallet transfers and alerts me when whales are moving crypto to exchanges",
                "difficulty": "intermediate",
                "category": "onchain",
            },
            {
                "id": "mean-reversion",
                "name": "RSI Mean Reversion",
                "description": "Buy oversold, sell overbought using RSI",
                "prompt": "Create a mean reversion strategy that buys when RSI is below 30 and sells when RSI is above 70",
                "difficulty": "intermediate",
                "category": "technical",
            },
            {
                "id": "news-trader",
                "name": "News Event Trader",
                "description": "React to major news events in real-time",
                "prompt": "Create an agent that monitors crypto news and trades based on major announcements like ETF approvals or regulation news",
                "difficulty": "advanced",
                "category": "news",
            },
            {
                "id": "arbitrage",
                "name": "Cross-Exchange Arbitrage",
                "description": "Exploit price differences between exchanges",
                "prompt": "Create an arbitrage bot that monitors BTC price on Coinbase and Binance and executes trades when there's a significant price difference",
                "difficulty": "advanced",
                "category": "arbitrage",
            },
            {
                "id": "prediction-market",
                "name": "Prediction Market Bot",
                "description": "Trade on Polymarket based on probability analysis",
                "prompt": "Create an agent that analyzes prediction market odds on Polymarket and trades when it detects mispriced probabilities",
                "difficulty": "advanced",
                "category": "prediction",
            },
        ]
    }


@router.post("/templates/{template_id}/expand")
async def expand_template(
    template_id: str,
    customizations: dict = {},
    current_user: User = Depends(get_current_user),
):
    """Expand a quick-start template into a full workflow"""
    templates = {
        "dca-btc": {
            "prompt": "Create a simple DCA bot that buys Bitcoin on a schedule",
            "defaults": {
                "asset": "BTC/USDT",
                "amount": 100,
                "frequency": "daily",
                "exchange": "coinbase"
            }
        },
        "sentiment-trader": {
            "prompt": "Create a sentiment-based trading agent",
            "defaults": {
                "asset": "ETH/USDT",
                "sentiment_sources": ["twitter", "reddit"],
                "threshold": 0.7,
                "exchange": "coinbase"
            }
        },
    }
    
    template = templates.get(template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Merge customizations with defaults
    config = {**template["defaults"], **customizations}
    
    # Generate expanded workflow using AI
    vibe = VibePrompt(
        prompt=template["prompt"],
        context=config
    )
    
    return await generate_agent_from_prompt(vibe, current_user, None)

