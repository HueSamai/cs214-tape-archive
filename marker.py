import os
import glob
import sys
import subprocess
TEST_DIR = "tests"
SRC_DIR = "src"
OUTPUT_DIR = "bin"
LOG_FILE = "res.log"
def main(argv):
    hand_no = int(argv[1])
    folder_name = ""
    if (hand_no < 5):
        folder_name = "sh" + str(hand_no)
    elif (hand_no == 5):
        folder_name = "mh"
    elif (hand_no <= 8):
        folder_name = "sh" + str(hand_no - 1)
    else:
        folder_name = "fh"
    log_file = open(LOG_FILE, "w")
    java_files = glob.glob(os.path.join(SRC_DIR, "**", "*.java"), recursive = True)
    if (os.path.isdir('bin')):
        made_bin = False
    else:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        made_bin = True
    try:
        compile_cmd = ["javac","-cp", "./lib/algs4.jar:./lib/stdlib.jar", "-d", OUTPUT_DIR] + java_files
        result =  subprocess.run(compile_cmd, universal_newlines = True, capture_output = True, check=True)
    except subprocess.CalledProcessError as e:
        print("Failure during build of project, test cases not run: \n" + e.stderr)
        log_file.writelines("Failure during build of project, test cases not run: \n" + e.stderr)
        log_file.write("Final mark: 0\n")
        return 0
    except FileNotFoundError:
        print("Error: 'javac' command not found. Ensure the JDK is installed and in your PATH.")
    total = len(os.listdir(TEST_DIR + "/" + folder_name + "/in")) * 100
    curr_total = 0
    for f in os.listdir(TEST_DIR + "/" + folder_name + "/in"):
        fname = f.split(".")[0]
        fexpout = open(TEST_DIR + "/" + folder_name + "/out/" + fname + ".out")
        if (hand_no <= 5):
            log_file.write("==============================================================\n")
            log_file.write("java -cp ./bin:lib/stdlib.jar:lib/algs4.jar Khoe noGUI " + TEST_DIR + "/"  + folder_name + "/in/" + f + " 1\n")
            try:
                result = subprocess.run(["java", "-cp", "./bin:lib/stdlib.jar:lib/algs4.jar", "Khoe", "noGUI", TEST_DIR + "/"  + folder_name + "/in/" + f, "1"], capture_output = True, encoding="utf-8", check=True, timeout=10)
            except TimeoutError:
                log_file.write("Timeout error during execution:\n" + e.stderr)
                log_file.write("Mark: 0")
                continue
            except subprocess.CalledProcessError as e:
                log_file.write("Runtime error during execution:\n" + e.stderr)
                log_file.write("Mark: 0")
                continue
        else:
            inp = open(TEST_DIR + "/"  + folder_name + "/in/" + fname + ".in")
            infile = inp.readline().strip()
            type = inp.readline().strip()
            rest = inp.read()
            log_file.write("==============================================================\n")
            log_file.write("java -cp ./bin:lib/stdlib.jar:lib/algs4.jar Khoe noGUI " + TEST_DIR + "/"  + folder_name + "/src/" + infile + " 2 " + type + " \n")
            log_file.write(TEST_DIR + "/"  + folder_name + "/in/" + fname + ".in\n")
            try:
                result = subprocess.run(["java","-cp", "./bin:lib/stdlib.jar:lib/algs4.jar", "Khoe", "noGUI", TEST_DIR + "/"  + folder_name + "/src/" + infile, "2", type], capture_output = True, encoding="utf-8", input=rest, check=True,timeout=15)
            except  TimeoutError:
                log_file.write("Timeout error during execution:\n" + e.stderr)
                log_file.write("Mark: 0")
                continue
            except subprocess.CalledProcessError as e:
                log_file.write("Runtime error during execution:\n" + e.stderr)
                log_file.write("Mark: 0")
                continue
        act_stdout = result.stdout
        act_lines = act_stdout.split("\n")[:-1]
        mark = 0
        total_mark = 0
        exp = []
        for line in fexpout:
            exp.append(line)
        if (hand_no <= 3):
            total_mark = len(exp)
            if (len(exp) < len(act_lines)):
                mark += len(exp) - len(act_lines)
                log_file.write("Penalty due to extra lines: " + str(mark) + "\n")
        else:
            total_mark = len(exp) * 10
            if (len(exp) < len(act_lines)):
                mark += (len(exp) - len(act_lines)) * 10
                log_file.write("Penalty due to extra lines: " + str(mark) + "\n")
        not_exact = []
        if (len(exp) == 0):
            if (len(act_lines) != 0):
                log_file.write("Mark: 0")
                continue
            else:
                curr_total += 100
                log_file.write("Mark: 100")
                continue
        for entry in exp:
            section = entry.split("#")
            found = False
            i = 0
            while i < len(act_lines):
                actual = act_lines[i].split("#")
                if (actual[0].strip() == section[0].strip()):
                    if (hand_no <= 2):
                        found = True
                        act_lines.pop(i)
                        mark += 1
                        break
                    if (hand_no >= 6):
                        if actual[0].strip() == "Not Found":
                            found = True
                            mark += 10
                            break
                    if (actual[1].strip() == section[1].strip()):
                        if (actual[2].strip() == section[2].strip()):
                            if (hand_no == 3):
                                found = True
                                act_lines.pop(i)
                                mark += 1
                                break
                            if (actual[3].strip() == section[3].strip()):
                                if (actual[4].strip() == section[4].strip()):
                                    found = True
                                    act_lines.pop(i)
                                    mark += 10
                                    break
                i = i + 1
            if not(found):
                not_exact.append(entry)
        if (len(not_exact) > 0):
            log_file.write("Non-exact lines found: \n")
            for line in act_lines:
                log_file.write(line + "\n")
            log_file.write("Lines expected: \n")
            log_file.writelines(not_exact)
        if (hand_no >= 4):
            for entry in not_exact:
                section = entry.split("#")
                max_index = 0
                max_score = 0
                curr_index = 0
                if (len(act_lines) == 0):
                    break
                for line in act_lines:
                    curr_score = 0
                    actual = act_lines[curr_index].split("#")
                    if (len(actual) > 0 and actual[0].strip() == section[0].strip()):
                        if (len(actual) > 1 and actual[1].strip() == section[1].strip()):
                            if (len(actual) > 2 and actual[2].strip() == section[2].strip()):
                                if (len(actual) > 3 and actual[3].strip() == section[3].strip()):
                                    if (hand_no > 6):
                                        curr_score += 9
                                    else:
                                        curr_score += 8
                    if (hand_no >= 4):
                        if ((len(actual) > 4 and len(section) > 4) and actual[4].strip() == section[4].strip()):
                            if (hand_no > 6):
                                curr_score += 1
                            else:
                                curr_score += 2
                    if (curr_score > max_score):
                        max_score = curr_score
                        max_index = curr_index
                    curr_index += 1
                mark += max_score
                act_lines.pop(max_index)
        if mark < 0:
            mark = 0
        perc_mark = mark / total_mark * 100
        curr_total += perc_mark
        log_file.write("Mark: " + str(perc_mark) + "\n")
    final_mark = curr_total / total * 100
    log_file.write("Final Mark: " + str(final_mark) + "\n")
    print(str(final_mark) + "%")
    if (made_bin):
        for file in os.listdir('bin'):
            os.remove('bin/' + file)
        os.rmdir('bin')
    return final_mark
if __name__ == "__main__": main(sys.argv)
