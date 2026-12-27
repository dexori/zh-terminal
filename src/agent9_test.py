from agent9 import validate_command


def main():
    good, error = validate_command('pwd', 'read')
    assert good == ['pwd'] and not error
    for command in ('rm -rf x', 'ls | wc -l', 'python3 -c x', 'sudo ls'):
        argv, error = validate_command(command, 'read')
        assert argv is None and error
    argv, error = validate_command('find . -type f', 'inspect')
    assert argv and not error
    print('agent safety checks passed')


if __name__ == '__main__':
    main()
