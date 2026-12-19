"""Shows which labs you have fixed. Run: python check.py"""
import io
import sys
import unittest

LABS = [
    ("1", "System prompt leak", "tests.test_lab1_prompt_leak"),
    ("2", "Prompt injection", "tests.test_lab2_prompt_injection"),
    ("3", "Unsafe output handling", "tests.test_lab3_output_handling"),
    ("4", "Retrieval data leak", "tests.test_lab4_retrieval"),
]


def readable(test):
    return test._testMethodName.removeprefix("test_").replace("_", " ")


def main():
    fixed = 0
    print()
    for number, name, module in LABS:
        suite = unittest.defaultTestLoader.loadTestsFromName(module)
        result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
        failing = [test for test, _ in result.failures + result.errors]
        if not failing:
            fixed += 1
            print(f"  Lab {number}  {name:<24} FIXED")
        else:
            print(f"  Lab {number}  {name:<24} still vulnerable")
            for test in failing:
                print(f"          - {readable(test)}")
    print(f"\n  {fixed} of {len(LABS)} labs fixed.\n")
    return 0 if fixed == len(LABS) else 1


if __name__ == "__main__":
    sys.exit(main())
