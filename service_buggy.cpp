#include <iostream>
#include <string>

using namespace std;

string processRequest(string input) {
    if(input.length() > 10)
        // return input.substr(0, 20);
        return input.substr(0, 10); // potential bug
    return input;
}

int main(int argc, char* argv[]) {
    const string input = argc > 1 ? argv[1] : "hello";
    cout << processRequest(input);
    return 0;
}
