import calendar
from datetime import datetime, timedelta
import json
import questionary
import os
import pandas as pd
from collections import defaultdict
import seaborn as sn
from tabulate import tabulate
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from babel.dates import format_date
from colorama import Fore, Style
import numpy as np

chart_month = None

if not os.path.exists('datas.json'):
    with open('datas.json', 'w') as f:
        json.dump([], f)

def main_menu():
    print(f"\n{Fore.MAGENTA}EXPENSE TRACKER\n")
    opt = questionary.select(
        "What would you like to do?",
        choices=[
            "Add new expense", "View all expenses",
            "This month's report", "All month's report",
            "yearly report", "Compare months",
            "Last 30 days summary", "Exit"
        ],
    ).ask()
    if opt == "Add new expense":
        add_expense()
    elif opt == "View all expenses":
        track_expense()
    elif opt == "This month's report":
        month_report()
    elif opt == "All month's report":
        all_month_report()
    elif opt == "yearly report":
        yearly_report()
    elif opt == "Compare months":
        compare_months()
    elif opt == "Last 30 days summary":
        last_30()
    elif opt == "Exit":
        exit()


def add_expense():
    expense_data = []
    dictt = {}
    category = input("Expense category: ").title()
    if category == "":
        main_menu()
    try:
        expense = float(input("Amount: $"))
        if expense < 0:
            print("Please enter a positive amount.")
            main_menu()
    except ValueError:
        print("Invalid! Please enter a number.")
        main_menu()

    d = datetime.now()
    datee = format_date(d, format='medium', locale="en")
    month_name = format_date(d, format='MMMM', locale='en')
    year = d.year

    dictt["category"] = category
    dictt["expense"] = f"{expense}$"
    dictt["date"] = datee
    dictt["month name"] = month_name
    dictt["year"] = year

    expense_data.clear()

    try:
        with open('datas.json', 'r') as f:
            expense_data.extend(json.load(f))

    except (FileNotFoundError, json.JSONDecodeError):
        print("Data file not found.")
        main_menu()

    expense_data.append(dictt.copy())
    with open('datas.json', 'w') as f:
        json.dump(expense_data, f)
    dictt.clear()
    print(f"{Fore.MAGENTA}Expense added successfully")
    n = questionary.select("What’s your next action?",
                           choices=["View all expenses", "Add new expense", "Monthly report", "Return", "Exit"],
                           ).ask()
    if n == "View all expenses":
        track_expense()
    elif n == "Add new expense":
        add_expense()
    elif n == "Return":
        main_menu()
    elif n == "Monthly report":
        month_report()
    elif n == "Exit":
        exit()


def track_expense():
    if os.path.exists('datas.json'):
        try:
            with open('datas.json', 'r') as f:
                json_data = json.load(f)
                df = pd.DataFrame.from_dict(json_data)
                df["date"] = pd.to_datetime(df["date"], format="%b %d, %Y").dt.date
                df = df.sort_values(by="date", ascending=False)
                for i in range(0, len(df), 20):
                    lose = (df.iloc[i:i + 20, :3])
                    print(
                        tabulate(
                            lose,
                            headers="keys",
                            tablefmt="fancy_grid",
                            stralign="center",
                            showindex=True
                        )
                    )

                    g = input("Press Enter for next page or any other key to pass...")
                    if g != "":
                        break

        except (FileNotFoundError, json.JSONDecodeError):
            print("Data file not found.")
            main_menu()

        n = questionary.select("What would you like to do with your expenses?",
                               choices=[
                                   "Remove an expense",
                                   "Add an expense",
                                   "Return",
                                   "Exit",
                               ],
                               ).ask()
        if n == "Return":
            main_menu()
        elif n == "Remove an expense":
            remove_expense()
        elif n == "Add an expense":
            add_expense()
        elif n == "Exit":
            exit()
    else:
        print("File does not exist!")
        main_menu()


def remove_expense():
    try:
        with open('datas.json', 'r') as f:
            xx = json.load(f)

    except (FileNotFoundError, json.JSONDecodeError):
        print("File does not exist!")
        main_menu()

    rem_list = [
        f"{item['category']} {item['expense']} ({item['date']})"
        for i, item in enumerate(xx, start=1)
    ]
    rem_list = rem_list[::-1]
    rem_list.insert(0, "Return")
    c = questionary.select(
        "Which expense would you like to remove?",
        choices=rem_list,
    ).ask()
    to_remove = None

    for item in xx:
        if f"{item['category']} {item['expense']} ({item['date']})" == c:
            to_remove = item


        elif "Return" == c:
            track_expense()
            break

    if to_remove:
        print(f"{Fore.MAGENTA}Item was removed successfully!")
        xx.remove(to_remove)
        with open('datas.json', 'w') as f:
            json.dump(xx, f)

    else:
        print("No item in the list matched!")
        track_expense()

    b = questionary.select(
        "Would you want to...",
        choices=["Remove an expense", "Add an expense", "Return"],
    ).ask()
    if b == "Remove an expense":
        remove_expense()
    elif b == "Add an expense":
        add_expense()
    elif b == "Return":
        main_menu()


def month_report():
    global chart_month

    chart_month = format_date(datetime.now(), format='MMMM', locale='en')
    d = datetime.now()
    chart_year = d.year
    expense_dataa = []
    print(f"\n{Fore.MAGENTA}Monthly expenses report\033[0m")
    expense_dataa.clear()

    try:
        with open('datas.json', 'r') as f:
            expense_dataa.extend(json.load(f))

    except (FileNotFoundError, json.JSONDecodeError):
        print("File does not exist!")
        main_menu()

    category_totals = defaultdict(float)
    for item in expense_dataa:
        if item["month name"] == chart_month and item["year"] == d.year:
            category_totals[item["category"]] += float(item["expense"].replace("$", ""))
    if not category_totals:
        print(f"\nNo expense recorded for {chart_month}.\n")
        all_month_report()
    money = sum(category_totals.values())

    print(f"\n{Fore.MAGENTA}In this month:{Style.RESET_ALL}")
    print(f"\nYou've spent {Fore.GREEN}{money:.2f}${Style.RESET_ALL}"
          f" on {Fore.LIGHTBLUE_EX}{chart_month}{Style.RESET_ALL}.")

    month_num = datetime.strptime(chart_month, "%B").month
    print(f"\nYou spent the {Fore.LIGHTBLUE_EX}average{Style.RESET_ALL} of"
          f" {Fore.GREEN}{(money / calendar.monthrange(d.year, month_num)[1]):.2f}${Style.RESET_ALL} per day")

    print(f"\nIn total, You've spent {Fore.GREEN}{money:.2f}${Style.RESET_ALL} "
          f"on {Fore.LIGHTBLUE_EX}{chart_month}{Style.RESET_ALL}.\n\nHere's the list:\n")

    df_report = pd.DataFrame({
        'Category': category_totals.keys(),
        'Amount_Num': list(category_totals.values())
    })
    df_report = df_report.sort_values(by="Amount_Num", ascending=False)
    df_report['Amount'] = df_report['Amount_Num'].apply(lambda amt: f"{amt:,.2f}$")
    print(
        tabulate(
            df_report[['Category', 'Amount']],
            headers="keys",
            tablefmt="fancy_grid",
            stralign="center",
            showindex=False
        )
    )

    print(f"\n\n{Fore.MAGENTA}You spent the most on:{Style.RESET_ALL}\n")
    sortedd = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)[:3]
    for item in sortedd:
        print(f"{Fore.LIGHTBLUE_EX}{item[0]}{Style.RESET_ALL}, {Fore.GREEN}{item[1]:.2f}${Style.RESET_ALL}")

    print("\n\n")
    month_chart(chart_month, chart_year)

    c = questionary.select("What would you like to do next?",
                           choices=["Check previous months expenses report", "Return", "Exit"],
                           ).ask()
    if c == "Check previous months expenses report":
        return all_month_report()
    elif c == "Return":
        return main_menu()
    elif c == "Exit":
        exit()


def all_month_report(year=None):
    global chart_month

    now = datetime.now()
    year = year or now.year

    months_all = [
        "January", "February", "March", "April",
        "May", "June", "July", "August",
        "September", "October", "November", "December"
    ]

    if year == now.year:
        months = months_all[: now.month]
        choices = months + [str(year - 1), "Return"]
    else:
        months = months_all[:]
        choices = [str(year + 1)] + months + [str(year - 1), "Return"]

    c = questionary.select(f"Select a month (Year {year}):",
                           choices=choices,
                           ).ask()
    if c == "Return":
        return main_menu()
    if c.isdigit():
        return all_month_report(int(c))

    try:
        with open('datas.json', 'r') as f:
            data = json.load(f)

    except (FileNotFoundError, json.JSONDecodeError):
        print("File does not exist!")
        main_menu()

    category_totals = defaultdict(float)
    for item in data:
        if item["month name"] == c and item.get("year") == year:
            category_totals[item["category"]] += float(item['expense'].replace("$", ""))

    if category_totals:
        chart_month = c
        chart_year = year
        total = sum(category_totals.values())

        month_num = datetime.strptime(c, "%B").month

        print(f"\nYou've spent {Fore.GREEN}{total:.2f}${Style.RESET_ALL}"
              f" on {Fore.LIGHTBLUE_EX}{c} {year}{Style.RESET_ALL}.")

        print(f"\nYou spent the {Fore.LIGHTBLUE_EX}average{Style.RESET_ALL} of"
              f" {Fore.GREEN}{(total / calendar.monthrange(year, month_num)[1]):.2f}${Style.RESET_ALL} per day")

        print(f"\n\nHere's the list:\n")

        df_report = pd.DataFrame({
            'Category': category_totals.keys(),
            'Amount_Num': list(category_totals.values())
        })
        df_report = df_report.sort_values(by="Amount_Num", ascending=False)
        df_report['Amount'] = df_report['Amount_Num'].apply(lambda amt: f"{amt:.2f}$")
        print(
            tabulate(
                df_report[['Category', 'Amount']],
                headers="keys",
                tablefmt="fancy_grid",
                stralign="center",
                showindex=False
            )
        )

        print(f"\n\n{Fore.MAGENTA}You spent the most on:{Style.RESET_ALL}\n")
        sortedd = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)[:3]
        for item in sortedd:
            print(f"{Fore.LIGHTBLUE_EX}{item[0]}{Style.RESET_ALL}, {Fore.GREEN}{item[1]:.2f}${Style.RESET_ALL}")
        print("\n\n")
    return month_chart(chart_month, chart_year)


def month_chart(chart_month, chart_year):
    if os.path.exists('datas.json'):
        try:
            with open('datas.json', 'r') as f:
                category_totals = defaultdict(float)
                form = json.load(f)
                for item in form:
                    if item.get("year") == chart_year and item.get("month name") == chart_month:
                        category_totals[item["category"]] += float(item["expense"].replace("$", ""))

        except (FileNotFoundError, json.JSONDecodeError):
            print("File does not exist!")
            main_menu()

        if not category_totals:
            print(f"No expenses found for {chart_month} {chart_year}.")
            return
    else:
        print("File does not exist!")
        return

    labels = list(category_totals.keys())
    values = list(category_totals.values())
    l = sum(values)

    if not labels or not values:
        print(f"No data to plot for {chart_month} {chart_year}.")
        return

    def autopct_format(values):
        def inner(pct):
            total = sum(values)
            val = float(round(pct * total / 100.0))
            return f"{pct:.1f}%\n({val}$)"

        return inner

    plt.figure(figsize=(8, 6))
    colors = sn.color_palette("pastel", len(labels))
    try:
        plt.pie(values,
                labels=labels,
                colors=colors,
                autopct=autopct_format(values),
                textprops={'fontfamily': 'Bahnschrift'},
                startangle=40)
        plt.legend(labels,
                   title="Categories",
                   loc="best",
                   )

        plt.title(f"Expenses for {chart_month} {chart_year}\n{l:.2f}$",
                  pad=16,
                  fontweight='bold',
                  family='Bahnschrift',
                  color='#003087'
                  )
        plt.axis('equal')
        plt.tight_layout()
        plt.show()

    except Exception as e:
        print(f"Error displaying chart: {e}")
        plt.savefig('expenses_pie_chart.png')
        print("Chart saved as 'expenses_pie_chart.png' in your working directory.")
    finally:
        plt.close()
        return all_month_report(chart_year)


def yearly_report():
    global chart_year

    d = datetime.today()
    i = d.year
    i = int(i)

    try:
        if os.path.exists('datas.json'):
            with open('datas.json', 'r') as f:
                form = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, UnboundLocalError):
        print("File does not exist!")
        main_menu()

    category_totals = defaultdict(float)

    choices = [str(i - n) for n in range(1, 11)]
    choices.append("Return")

    c = questionary.select(message="Which year would you like to view?",
                           choices=choices).ask()

    if c == "Return":
        main_menu()
        return

    try:
        for item in form:
            if item.get("year") == int(c):
                category_totals[item["category"]] += float(item['expense'].replace("$", ""))

    except (KeyError, TypeError, UnboundLocalError, FileNotFoundError, json.JSONDecodeError):
        print("No data to plot for this year.")
        return main_menu()

    df = pd.DataFrame.from_dict(category_totals, orient='index', columns=['Total']).reset_index()
    df.columns = ['Category', 'Total']

    print(f"{Fore.MAGENTA}Your total expenses for year {c}{Style.RESET_ALL}: "
          f"{Fore.GREEN}{sum(category_totals.values()):.2f}${Style.RESET_ALL}")
    print(f"\nYou spent the {Fore.LIGHTBLUE_EX}average{Style.RESET_ALL} of"
          f" {Fore.GREEN}{(sum(category_totals.values()) / 12):.2f}${Style.RESET_ALL} each month.")
    print(
        tabulate(
            df,
            headers="keys",
            tablefmt="fancy_grid",
            stralign="center",
        ))
    print(f"\n\n{Fore.MAGENTA}You spent the most on:{Style.RESET_ALL}\n")
    sortedd = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)[:6]
    for item in sortedd:
        print(f"{Fore.LIGHTBLUE_EX}{item[0]}{Style.RESET_ALL}, {Fore.GREEN}{item[1]:.2f}${Style.RESET_ALL}")
    year_chart(c, category_totals, df)


def year_chart(c, category_totals, df):
    if df.empty:
        print(f"No expenses found for {c}.")
        return

    labels = list(category_totals.keys())
    values = list(category_totals.values())
    l = sum(values)

    def autopct_format(values):
        def inner(pct):
            total = sum(values)
            val = float(round(pct * total / 100.0))
            return f"{pct:.1f}%\n({val}$)"

        return inner

    plt.figure(figsize=(8, 6))
    colors = sn.color_palette("pastel", len(labels))
    try:
        plt.pie(
            values,
            labels=labels,
            colors=colors,
            autopct=autopct_format(values),
            textprops={'fontfamily': 'Bahnschrift'},
            startangle=40
        )
        plt.legend(labels,
                   title="Categories",
                   loc="best",
                   )

        plt.title(f"Expenses for {c}\n{l:.2f}$",
                  pad=16,
                  fontweight='bold',
                  family='Bahnschrift',
                  color='#003087'
                  )
        plt.axis('equal')
        plt.tight_layout()
        plt.show()
    except Exception as e:
        print(f"Error displaying chart: {e}")
        plt.savefig('expenses_pie_chart.png')
        print("Chart saved as 'expenses_pie_chart.png' in your working directory.")
    finally:
        plt.close()
        yearly_report()


def last_30():
    det_date = datetime.today() - timedelta(days=30)
    category_totals = defaultdict(float)

    try:
        with open('datas.json', 'r') as f:
            form = json.load(f)
            for item in form:
                h = datetime.strptime(item["date"], "%b %d, %Y")
                if h > det_date:
                    category_totals[item["category"]] += float(item['expense'].replace("$", ""))

            print(f"\n{Fore.MAGENTA}In the last 30 days:{Style.RESET_ALL}")
            total_30_expense = sum(category_totals.values())

            print(f"\nYou spent the {Fore.LIGHTBLUE_EX}average{Style.RESET_ALL} of"
                  f" {Fore.GREEN}{total_30_expense / 30}${Style.RESET_ALL} per day")

            print(f"\nIn total, You've spent {Fore.GREEN}{total_30_expense:.2f}${Style.RESET_ALL} "
                  f"in the {Fore.LIGHTBLUE_EX}last 30 days{Style.RESET_ALL}.\n\nWhich were...\n")

            for cat, total in category_totals.items():
                print(f"{Fore.GREEN}{total:.2f}${Style.RESET_ALL} on"
                      f" {Fore.LIGHTBLUE_EX}{cat}{Style.RESET_ALL}")

            print(f"\n\n{Fore.MAGENTA}You spent the most on:{Style.RESET_ALL}\n")
            sortedd = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)[:3]
            for item in sortedd:
                print(f"{Fore.LIGHTBLUE_EX}{item[0]}{Style.RESET_ALL},"
                      f" {Fore.GREEN}{item[1]:.2f}${Style.RESET_ALL}")
    except (FileNotFoundError, json.JSONDecodeError):
        print("No data found for the last 30 days.")
        return main_menu()


def compare_months(year=None):
    months_all = [
        "January", "February", "March", "April",
        "May", "June", "July", "August",
        "September", "October", "November", "December"
    ]

    now = datetime.now()
    year = year or now.year
    category_totals1 = defaultdict(float)
    category_totals2 = defaultdict(float)

    while True:
        if year == now.year:
            months = months_all[: now.month]
            choices = months + [str(year - 1), "Return"]
        else:
            months = months_all[:]
            choices = [str(year + 1)] + months + [str(year - 1), "Return"]

        c = questionary.checkbox(f"Select two months (Year {year}):",
                                 choices=choices,
                                 ).ask()
        if "Return" in c:
            return main_menu()

        elif any(choice.isdigit() for choice in c):
            d = next(int(choice) for choice in c if choice.isdigit())
            return compare_months(d)

        else:
            try:
                with open('datas.json', 'r') as f:
                    form = json.load(f)

                    if len(c) == 2:
                        print(f"You picked: {c[0]}, {c[1]}")
                        break

                    elif len(c) > 2:
                        print(f"You picked {len(c)} items. Please reselect.\n")
                        return compare_months()

            except (FileNotFoundError, json.JSONDecodeError):
                print("No data to plot for these months.")
                return main_menu()

    try:
        for item in form:
            if item["year"] == year and item["month name"] == c[0]:
                category_totals1[item["category"]] += float(item['expense'].replace("$", ""))

            elif item["year"] == year and item["month name"] == c[1]:
                category_totals2[item["category"]] += float(item['expense'].replace("$", ""))

    except (FileNotFoundError, json.JSONDecodeError, UnboundLocalError):
        print("No data to plot for these months.")
        return main_menu()

    union = list(sorted(set(category_totals1.keys()) | set(category_totals2.keys())))

    rows = []
    for cat in union:
        v1 = category_totals1.get(cat, 0)
        v2 = category_totals2.get(cat, 0)

        if v1 == 0 and v2 == 0:
            diff = 0
        else:
            diff = f"{((v2 - v1) / v1 * 100):.2f}%" if v1 != 0 else float('inf')

        rows.append([cat, v1, v2, diff])

    print(
        tabulate
            (
            rows,
            headers=[f"{Fore.MAGENTA}Category{Style.RESET_ALL}",
                     f"{Fore.MAGENTA}{c[0]} Value{Style.RESET_ALL}",
                     f"{Fore.MAGENTA}{c[1]} Value{Style.RESET_ALL}",
                     f"{Fore.MAGENTA}% Difference{Style.RESET_ALL}", ],
            floatfmt=".2f",
            stralign="center",
        )
    )

    categories = list(union)
    month1 = [category_totals1.get(cat, 0) for cat in categories]
    month2 = [category_totals2.get(cat, 0) for cat in categories]

    x = np.arange(len(categories))
    width = 0.35

    fig, ax = plt.subplots()
    bars1 = ax.bar(x - width / 2, month1, width, label=c[0])
    bars2 = ax.bar(x + width / 2, month2, width, label=c[1])

    ax.set_ylabel("Expenses ($)")
    ax.set_title("Comparison of Monthly Expenses by Category")
    ax.set_xticks(x)
    ax.set_xticklabels(categories)

    ax.bar_label(bars1, padding=3)
    ax.bar_label(bars2, padding=3)

    plt.show()


if __name__ == "__main__":
    main_menu()
