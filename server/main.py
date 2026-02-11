import sys
import json # JSON 처리를 위해 추가
from agents.brain import create_brain_crew
from agents.production import create_production_crew
from agents.audio import create_audio_crew # 추가됨

if __name__ == "__main__":
    print("🎬 Shorts Factory AI 시작합니다...")
    
    # 1. 주제 입력
    raw_topic = input("\n쇼츠 주제를 입력하세요: ")
    topic = raw_topic.encode('utf-8', 'ignore').decode('utf-8').strip()
    
    if not topic:
        print("주제를 입력해주세요.")
        sys.exit()

    print(f"\nPhase 1: '{topic}' 기획 중...")
    final_plan = create_brain_crew(topic)
    
    print("\n\nPhase 2: 대본 및 이미지 소스 확보 중...")
    script_with_assets = create_production_crew(final_plan)
    
    print("\n\nPhase 3: 목소리 및 자막 생성 중...")
    # Production 단계의 결과(script_with_assets)는 JSON 형태의 문자열일 수 있으므로
    # Audio 단계로 그대로 넘깁니다.
    audio_result = create_audio_crew(script_with_assets)
    
    print("\n\n########################")
    print("## 최종 완료 ##")
    print("########################\n")
    print("1. 기획안 완료")
    print("2. 대본 및 이미지 URL 확보 완료")
    print(f"3. 오디오 결과: {audio_result}")
    
    # (선택) 중간 결과 확인용 출력
    print(script_with_assets)