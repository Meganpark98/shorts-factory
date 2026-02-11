import os
from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# 최신 Gemini 2.0 Flash 모델로 설정
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash", # 확인하신 리스트의 최신 모델
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.7 # 창의적인 아이디어를 위해 설정
)

# --- 에이전트 정의 (이전과 동일하지만 llm 설정 확인) ---

idea_generator = Agent(
    role='Shorts Idea Generator',
    goal='{topic}에 대해 조회수가 폭발할 만한 참신한 쇼츠 아이디어를 제안합니다.',
    backstory='당신은 전 세계의 틱톡, 쇼츠 트렌드를 꿰뚫고 있는 크리에이티브 디렉터입니다.',
    llm=llm,
    verbose=True
)

optimist = Agent(
    role='Marketing Optimist',
    goal='제안된 아이디어의 바이럴 가능성을 분석하고 장점을 극대화할 방안을 찾습니다.',
    backstory='당신은 긍정적인 마인드를 가진 마케팅 전문가입니다.',
    llm=llm,
    verbose=True
)

pessimist = Agent(
    role='Critical Analyst',
    goal='아이디어의 약점을 찾고 리스크를 지적하여 현실적인 비판을 던집니다.',
    backstory='당신은 매우 냉철한 비평가입니다.',
    llm=llm,
    verbose=True
)

executive_producer = Agent(
    role='Executive Producer',
    goal='팀원들의 토론을 보고 이 아이디어를 제작할지, 아니면 수정 보완할지 최종 결정합니다.',
    backstory='당신은 수백만 구독자를 보유한 채널의 총괄 프로듀서입니다.',
    llm=llm,
    verbose=True
)

# --- 태스크 및 크루 생성 함수 (이전과 동일) ---

def create_brain_crew(topic):
    task_ideation = Task(
        description=f"주제 {topic}에 대한 3가지 쇼츠 아이디어를 제안하세요. 한국어로 답변하세요.",
        agent=idea_generator,
        expected_output="3가지 구체적인 쇼츠 컨셉과 핵심 후킹 문구"
    )

    task_review = Task(
        description="제안된 아이디어들에 대해 낙관론자와 비관론자가 각각 분석을 진행하고 토론하세요. 한국어로 답변하세요.",
        agent=executive_producer,
        expected_output="각 아이디어에 대한 장단점 요약 보고서"
    )

    task_final_decision = Task(
        description="토론 결과를 바탕으로 가장 제작 가치가 높은 1개의 아이디어를 선정하고, 확정된 시나리오 방향을 제시하세요. 한국어로 답변하세요.",
        agent=executive_producer,
        expected_output="최종 확정된 1개의 쇼츠 기획안 (컨셉, 타겟, 기대효과 포함)"
    )

    brain_crew = Crew(
        agents=[idea_generator, optimist, pessimist, executive_producer],
        tasks=[task_ideation, task_review, task_final_decision],
        process=Process.sequential
    )
    
    return brain_crew.kickoff()