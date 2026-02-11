import os
from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.tts_tool import EdgeTTSTool
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

tts_tool = EdgeTTSTool()

# 오디오 감독 에이전트
audio_director = Agent(
    role='Audio & Subtitle Director',
    goal='대본을 가장 자연스러운 AI 목소리로 변환하고, 정확한 타이밍의 자막 파일을 생성합니다.',
    backstory='당신은 수천 편의 쇼츠 오디오를 믹싱한 사운드 엔지니어입니다. 목소리의 톤과 자막의 싱크를 완벽하게 맞춥니다.',
    llm=llm,
    tools=[tts_tool],
    verbose=True
)

def create_audio_crew(script_json):
    # 1. 오디오/자막 생성 태스크
    task_generate_audio = Task(
        description=f"""
        1. 다음 대본 데이터(JSON)를 확인하세요:
        {script_json}
        
        2. 'Edge TTS Generator' 도구를 사용하여 이 대본 전체를 읽는 오디오 파일(.mp3)과 자막 파일(.srt)을 생성하세요.
        
        3. 도구 사용이 성공하면, 생성된 파일의 경로를 최종 답변으로 반환하세요.
        """,
        agent=audio_director,
        expected_output="Path to the generated MP3 and SRT files."
    )

    audio_crew = Crew(
        agents=[audio_director],
        tasks=[task_generate_audio],
        process=Process.sequential,
        verbose=True
    )
    
    return audio_crew.kickoff()