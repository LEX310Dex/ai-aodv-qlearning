// Unit tests for the Q-learning agent used inside AI-AODV (no ns-2 needed).
// Build: g++ -std=c++17 -I03-ai-aodv tests/test_qlearning.cc 03-ai-aodv/qlearning.cc -o test_qlearning
#include "qlearning.h"
#include <cassert>
#include <cstdio>
#include <vector>

int main() {
    const std::vector<int> actions = {0, 1};   // 0 = forward RREQ, 1 = drop RREQ
    const int GOOD_LINK = 10, NEUTRAL_LINK = 5, BAD_LINK = 2;

    // Pure exploitation: with an empty Q-table the first action (forward) wins ties.
    QLearning agent(0.1, 0.9, 0.0);
    assert(agent.chooseAction(7, actions, GOOD_LINK, 0.0) == 0);

    // A positive reward for "drop" in state 7 makes the agent prefer dropping there...
    agent.updateQ(7, 1, 1.0, 7, actions, GOOD_LINK, 0.0);
    assert(agent.chooseAction(7, actions, GOOD_LINK, 0.0) == 1);
    // ...but not in an unrelated state (tabular Q-learning).
    assert(agent.chooseAction(8, actions, GOOD_LINK, 0.0) == 0);

    // Repeated rewards for forwarding converge towards the Bellman fixed point r / (1 - gamma).
    QLearning conv(0.5, 0.9, 0.0);
    for (int i = 0; i < 500; ++i) conv.updateQ(3, 0, 1.0, 3, actions, NEUTRAL_LINK, 0.0);
    assert(conv.chooseAction(3, actions, NEUTRAL_LINK, 0.0) == 0);

    // Poor links and congestion reduce the effective reward: a +1 reward becomes -1 (bad link,
    // congestion > 0.7), so the penalised action ends up below the untouched one.
    QLearning pen(0.1, 0.9, 0.0);
    pen.updateQ(4, 0, 1.0, 4, actions, BAD_LINK, 0.9);
    assert(pen.chooseAction(4, actions, GOOD_LINK, 0.0) == 1);

    // Full exploration: both actions are sampled.
    QLearning explore(0.1, 0.9, 1.0);
    bool seen[2] = {false, false};
    for (int i = 0; i < 200; ++i) seen[explore.chooseAction(1, actions, GOOD_LINK, 0.0)] = true;
    assert(seen[0] && seen[1]);

    // No legal action.
    assert(agent.chooseAction(1, {}, GOOD_LINK, 0.0) == -1);

    std::puts("all Q-learning tests passed");
    return 0;
}
