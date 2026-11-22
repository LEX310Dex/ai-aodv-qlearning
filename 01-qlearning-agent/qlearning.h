#ifndef QLEARNING_H
#define QLEARNING_H

#include <vector>
#include <random>  // Include for C++ random library
#include <map>
#include <cstdlib>  // Include cstdlib for rand() and RAND_MAX
#include <limits>  // For numeric_limits

class QLearning {
public:
    // Constructor to initialize Q-learning parameters
    QLearning(double learningRate = 0.1, double discountFactor = 0.9, double explorationRate = 0.2);

    // Method to choose the best action based on current state, link quality, and congestion level   (pour notre cas on fait ces parametres , car on vue que c'est mieux de faire comprendre le model la notion de "congestion" et "Qualite du noeud" pour qu'il soit bien intiligent dans le choix d'action )
    int chooseAction(int currentState, const std::vector<int>& possibleActions, 
                     int linkQuality, double congestionLevel);

    // Method to update the Q-table based on the reward and next state
    void updateQ(int state, int action, double reward, int nextState, const std::vector<int>& nextActions,       // cette methode comme vue ppt , elle toujour mis a jour les indfo du model , a chaque itiration et demande , pour qu'il s'entraine et choisient de nouveau action selon l'etat courant 
                 int linkQuality, double congestionLevel);

    // Method to set the learning rate
    void setLearningRate(double learningRate);

    // Method to set the discount factor
    void setDiscountFactor(double discountFactor);

    // Method to set the exploration rate
    void setExplorationRate(double explorationRate);

    // Method to print the Q-table (for debugging purposes)
    void printQTable() const;

private:
    // Q-table storing the state-action pair values
    std::map<std::pair<int, int>, double> Q;

    // Learning parameters
    double alpha;  // Learning rate (alpha)                              \\ les parametre de Q_learning pour l'apprentissage 
    double gamma;  // Discount factor (gamma)
    double epsilon; // Exploration rate (epsilon)

    double randomDouble() const;
};

#endif // QLEARNING_H
