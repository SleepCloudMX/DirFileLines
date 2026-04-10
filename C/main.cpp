#include <iostream>
#include "Tools.h"

using namespace std;

int main()
{
    string dir_path = R"(D:\Project\Python)";
    set<string> suffixes = {"py"};
    set<string> excluded = {
        "Others", "Lib", "tutorial", "backup", "venv",
        "manimlib", "example0", "Data", "Steganography"
    };
    cout << dir_path << ": " << dirFileLines(
        dir_path,   // 统计该文件夹中代码的行数
        true,       // 包含子文件夹
        suffixes,   // 需要统计的文件的后缀
        excluded    // 不统计这些文件夹
    ) << " lines" << endl;

    dir_path = R"(D:\Project\Python\AI)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Algorithm)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Contest)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Course)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Cube)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Draft)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Gadgets)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Learn)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;
    dir_path = R"(D:\Project\Python\Manim)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;

    dir_path = R"(D:\Project\Python\AI\DeepLearning\Course\Task2\crnn_bili)"; cout << dir_path << ": " << dirFileLines(dir_path, true, suffixes, excluded) << " lines" << endl;

    return 0;
}