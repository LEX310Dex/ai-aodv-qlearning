#include "qlearning.h"
#include <iostream>
#include <limits>
#include <cstdlib>
#include <ctime>

QLearning::QLearning(double learningRate, double discountFactor, double explorationRate) 
    : alpha(learningRate), gamma(discountFactor), epsilon(explorationRate) {
    std::srand(std::time(0)); // Seed for random number generation
}
int QLearning::chooseAction(int currentState, const std::vector<int>& possibleActions,
                             int linkQuality, double congestionLevel) {
    if (possibleActions.empty()) return -1; // No available actions

    // Epsilon-greedy strategy: decide between exploration and exploitation   \\ on a aussi ajouter ce epsilon pour rendre notre model a chaque fois de decider si'il explore de nouveau solution ou juste exploiter les cas courant sans diverger loin 
    if ((std::rand() % 100) < (epsilon * 100)) {
        // Explore: Choose a random action
        return possibleActions[std::rand() % possibleActions.size()];
    } else {
        // Exploit: Choose the action with the highest Q-value considering link quality and congestion level   \\comme vue pour nous on a imposer au model que ses actions doit changer et se baser selon l'etat du reseau et la congestion Ainsi la qualite du noeud (car c'est lui va dropper ou forwararder le paquet)
        double maxQ = -std::numeric_limits<double>::infinity();
        int bestAction = possibleActions[0];

        for (int action : possibleActions) {
            // Retrieve Q-value for the current state-action pair, default to 0 if it doesn't exist
            double qValue = Q.count({currentState, action}) ? Q[{currentState, action}] : 0.0;

            // Apply penalty for bad link quality or high congestion (e.g., penalize by multiplying with the values)
            double penalty = 1.0;
            if (linkQuality < 5) {  // Assuming 5 is a threshold for bad link quality
                penalty *= 1.5;  // Penalize poor link quality                                              \\ on a pose des normes qu'on va utiliser pour savoir la qualite du noeud et congestion , et si ces dernier sont bon on donne au model des recompense pour qu'il favorise ces decision dans ces cas de figure . si non penalite , on va voir dans AODV.cc comment on va faire 
            }
            if (congestionLevel > 0.7) {  // Assuming congestion level > 0.7 is considered high
                penalty *= 1.5;  // Penalize high congestion
            }

            // Adjust Q-value based on penalties (lower Q-values for bad conditions)
            double adjustedQValue = qValue * penalty;

            // Choose the action with the maximum adjusted Q-value
            if (adjustedQValue > maxQ) {
                maxQ = adjustedQValue;
                bestAction = action;
            }
        }
        return bestAction;
    }
}
void QLearning::updateQ(int state, int action, double reward, int nextState, const std::vector<int>& nextActions,
                        int linkQuality, double congestionLevel) {
    // Apply penalties to reward (e.g., higher penalty for high congestion and bad link quality)
    if (linkQuality < 5) {  // Penalize bad link quality                                                            \\ la mise a jour frequente pour update la Q-Table a chaque fois 
        reward -= 1.0;  // Penalty for poor link quality
    }
    if (congestionLevel > 0.7) {  // Penalize high congestion
        reward -= 1.0;  // Penalty for high congestion
    }

    // Update Q-value based on modified reward
    double maxQNext = 0.0;
    if (!nextActions.empty()) {
        maxQNext = -std::numeric_limits<double>::infinity();
        for (int nextAction : nextActions) {
            double qValue = Q.count({nextState, nextAction}) ? Q[{nextState, nextAction}] : 0.0;
            if (qValue > maxQNext) {
                maxQNext = qValue;
            }
        }
    }
    Q[{state, action}] += alpha * (reward + gamma * maxQNext - Q[{state, action}]);
}


void QLearning::setLearningRate(double learningRate) {
    alpha = learningRate;
}

void QLearning::setDiscountFactor(double discountFactor) {
    gamma = discountFactor;
}

void QLearning::setExplorationRate(double explorationRate) {
    epsilon = explorationRate;
}

double QLearning::randomDouble() const {
    return static_cast<double>(std::rand()) / static_cast<double>(RAND_MAX);
}

void QLearning::printQTable() const {
    for (const auto& entry : Q) {
        std::cout << "State: " << entry.first.first
                  << ", Action: " << entry.first.second
                  << ", Q-Value: " << entry.second << std::endl;
    }
}