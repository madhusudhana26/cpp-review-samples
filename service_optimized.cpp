#include <iostream>
#include <string>

using namespace std;

string processRequest(const string& input)
{
    return "Processed: " + input;
}

int main(int argc, char* argv[]) {
    const string input = argc > 1 ? argv[1] : "hello";
    cout << processRequest(input);
    return 0;
}
