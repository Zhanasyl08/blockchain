Проверка граничных случаев UTXO / стейкинга:

Review transactions.py and ledger.py for double-spend, unconfirmed-change, and stake/unstake edge cases under the rule that pending transactions only reserve confirmed outputs.

Тесты на атаки и целостность цепи:

Suggest unit tests for test.py covering forged signatures, modified transaction amounts, double-spends, wrong validator block headers, and total supply mismatches on replay.

Детерминированный выбор валидатора:

Explain any subtle bias or edge cases in stake-weighted validator selection using prev_hash and block_number, and how to make it reproducible in tests.

CLI и работа с двумя клиентами:

Help harden client.py input validation and error messages for invalid menu choices, missing wallet/chain files, and stale JSON reads between two terminals.

Ревью документации и защиты:

Turn this README and demo.py flow into a 3-minute live demo script with expected outputs and likely grader questions about textbook RSA limitations.
