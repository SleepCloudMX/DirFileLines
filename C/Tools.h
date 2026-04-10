#ifndef CL_PROJ_TOOLS_H
#define CL_PROJ_TOOLS_H

#include <iostream>
#include <dirent.h>
#include <sys/stat.h>
#include <string>
#include <fstream>
#include <queue>
#include <set>

using namespace std;

template <typename VST>
[[maybe_unused]] void traverseDirectory(
        const string& dirPath, VST visit, bool includeSubDirs = false,
        const set<string>& excludedDirs = {}) {
    queue<string> Q;        // 使用队列实现广度优先搜索.
    Q.push(dirPath);        // 主要是用递归的话, 编译器会警告, 很烦.
    struct dirent *entry;   // 文件夹里的一个条目, 可能是常规文件, 也可能是子文件夹等.
    while (!Q.empty()) {
        string subdirPath = Q.front();
        Q.pop();

        DIR *dir = opendir(subdirPath.c_str());
        if (dir == nullptr) {
            throw invalid_argument("Failed to open directory: " + subdirPath);
        }

        while ((entry = readdir(dir)) != nullptr) {
            string name = entry->d_name;                // 文件夹中的一个条目名
            if (name == "." || name == "..") continue;  // 当前目录和上一级目录

            struct stat stat_buf{};                 // 存储文件属性的结构体
            string fullPath(subdirPath + "\\");     // 该文件 (夹) 的路径 (可以是相对的)
            fullPath += name;                       // 分开写是为了便于 string 分配内存
            if (stat(fullPath.c_str(), &stat_buf) == -1) continue;

            if (S_ISDIR(stat_buf.st_mode) && includeSubDirs &&
                excludedDirs.count(name) == 0) {
                Q.push(fullPath);   // 是目录则递归处理 (虽然这里是迭代)
            } else if (S_ISREG(stat_buf.st_mode)) {
                visit(fullPath);        // 是文件则访问
            }
        }
        closedir(dir);
    }
}

[[maybe_unused]] int dirFileLines(
        const string& dirname, bool includeSubDirs= false,
        const set<string>& suffixes= {}, const set<string>& excludedDirs= {}) {
    // 计算文件夹中所有文件的行数, 如果最后一行为空行, 则不计入在内.
    // dirname 为要遍历的文件夹, 若无法打开则返回 -1. includeSubDirs 表示是否遍递归历子文件夹,
    // suffixes 表示允许遍历的文件后缀, 如 {"txt", "dat", ""}, 其中空字符串表示无后缀.
    string temp;
    int lines = 0;
    try {
        traverseDirectory(dirname, [&lines, &temp, &suffixes](const string& filename){
            // 传入匿名函数, 引用捕获待修改的变量等
            /* 有三种情况需要处理:
             * 1. 若 suffixes 为空, 即不传入文件后缀的限制, 默认为遍历所有后缀的文件
             * 2. 若 filename 中不存在 '.', 则一定为无后缀文件
             * 3. 若 filename 中存在 '.', 但是在最后一个 '/' 或 '\\' 之前, 则为无后缀文件
             * 4. 若 filename 存在 '.', 且在最后一个 '/' 或 '\\' 之后, 则为有后缀文件
             * */
            size_t indexDot = filename.rfind('.');
            size_t indexSlash = filename.find_last_of("/\\");
            if (suffixes.empty() || (indexDot == string::npos || indexDot < indexSlash) && suffixes.count("") ||
                indexDot != string::npos && indexDot > indexSlash && suffixes.count(filename.substr(indexDot + 1))
            ) {
                ifstream infile(filename);
                while (getline(infile, temp)) ++lines;
                infile.close();
            }
        }, includeSubDirs, excludedDirs);
        return lines;
    } catch (invalid_argument &err) {
        cout << err.what() << endl;
        return -1;
    }
}


#endif //CL_PROJ_TOOLS_H
