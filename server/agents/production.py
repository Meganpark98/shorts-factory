import os
from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.pexels_tool import PexelsSearchTool
from dotenv import load_dotenv

load_dotenv()

# Gemini 모델 설정
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

# 도구 인스턴스 생성
pexels_tool = PexelsSearchTool()

# 5. 시나리오 작가
script_writer = Agent(
    role='Shorts Script Writer',
    goal='확정된 기획안을 바탕으로 나레이션, 시각 묘사, 시간 배분이 포함된 쇼츠 대본을 작성합니다.',
    backstory='당신은 짧고 강렬한 쇼츠 문법을 완벽하게 이해하고 있는 스타 작가입니다.',
    llm=llm,
    verbose=True
)

# 6. 비주얼 에셋 디렉터
asset_creator = Agent(
    role='Visual Asset Director',
    goal='대본의 각 장면마다 Pexels 도구를 사용하여 실제 이미지 URL을 찾아 매칭합니다.',
    backstory='당신은 검색 능력이 탁월한 아트 디렉터입니다. 반드시 도구를 사용하여 실제 존재하는 URL만 제공합니다.',
    llm=llm,
    tools=[pexels_tool],
    verbose=True
)

def create_production_crew(final_plan):
    # 1. 대본 작성 태스크
    task_script = Task(
        description=f"""
        다음 기획안을 쇼츠 대본으로 변환하세요:
        '{final_plan}'
        
        [요구사항]
        - 출력은 반드시 JSON 리스트 형식이어야 함.
        - 각 객체는 scene, narration, visual_desc, search_keyword, duration 필드를 가져야 함.
        - search_keyword는 Pexels 검색에 적합한 영어 단어로 작성할 것.
        """,
        agent=script_writer,
        expected_output="JSON list of scenes."
    )

    # 2. 이미지 검색 태스크 (강제성 부여)
    task_assets = Task(
        description="""
        작성된 대본의 모든 장면을 확인하세요.
        각 장면의 'search_keyword'를 사용하여 반드시 'Pexels Image Search' 도구를 실행하고,
        그 결과(이미지 URL)를 'image_url' 필드에 추가하세요.
        절대로 URL을 상상해서 만들지 말고, 도구가 반환한 값만 사용하세요.
        """,
        agent=asset_creator,
        context=[task_script],
        expected_output="JSON list with real Pexels image URLs."
    )

    # Crew 생성 (들여쓰기 주의: def 안쪽에 있어야 함)
    production_crew = Crew(
        agents=[script_writer, asset_creator],
        tasks=[task_script, task_assets],
        process=Process.sequential,
        verbose=True
    )
    
    return production_crew.kickoff()