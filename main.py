from src.structured_output import main
from src.prompt_experiments import run_prompt_comparison
from src.confidence_test import run_confidence_test


def show_menu():
    print("\n" + "=" * 55)
    print("STRUCTURED OUTPUT AND COMMON MISTAKES")
    print("=" * 55)
    print("1. Compare plain prompting and JSON mode")
    print("2. Test bad prompts vs improved prompts")
    print("3. Test confidence field")
    print("4. Run all experiments")
    print("0. Exit")


def main_menu():
    while True:
        show_menu()
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            main()
        elif choice == "2":
            run_prompt_comparison()
        elif choice == "3":
            run_confidence_test()
        elif choice == "4":
            main()
            run_prompt_comparison()
            run_confidence_test()
        elif choice == "0":
            print("Exiting project.")
            break
        else:
            print("Please enter a valid option.")


if __name__ == "__main__":
    main_menu()
