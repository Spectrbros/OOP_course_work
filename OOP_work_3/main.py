from scenarios import run_all_scenarios, run_interactive


def main() -> None:
    while True:
        print("\nSelect mode:")
        print("1 - run scenarios")
        print("2 - interactive mode")
        print("exit - exit")
        choice = input("mode> ").strip().lower()
        if choice == "1":
            run_all_scenarios()
        elif choice == "2":
            run_interactive()
        elif choice == "exit":
            break
        else:
            print("Unknown mode")


if __name__ == "__main__":
    main()
