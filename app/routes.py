# app/routes.py
import csv
import io
from datetime import date

import pandas as pd
import plotly.express as px
import plotly.io as pio
from flask import (
    Blueprint,
    Response,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.forms import FilterForm, TransactionForm
from app.models import Transaction

bp = Blueprint('main', __name__)


@bp.route('/')
@bp.route('/index')
@login_required
def index():
    # Basic dashboard view
    page = request.args.get('page', 1, type=int)
    transactions = Transaction.query.filter_by(owner=current_user) \
        .order_by(Transaction.date.desc(), Transaction.timestamp.desc()) \
        .paginate(page=page, per_page=10)

    # Summary stats (this month)
    today = date.today()
    start_of_month = today.replace(day=1)

    income_this_month = db.session.query(db.func.sum(Transaction.amount)) \
        .filter(Transaction.user_id == current_user.id,
                Transaction.type == 'income',
                Transaction.date >= start_of_month).scalar() or 0.0

    expenses_this_month = db.session.query(db.func.sum(Transaction.amount)) \
        .filter(Transaction.user_id == current_user.id,
                Transaction.type == 'expense',
                Transaction.date >= start_of_month).scalar() or 0.0

    net_balance_this_month = income_this_month - expenses_this_month

    # Chart data (expenses by category this month)
    expenses_data = db.session.query(
        Transaction.category,
        db.func.sum(Transaction.amount).label('total_amount'),
    ) \
        .filter(Transaction.user_id == current_user.id,
                Transaction.type == 'expense',
                Transaction.date >= start_of_month) \
        .group_by(Transaction.category).all()

    expense_chart = None
    if expenses_data:
        df = pd.DataFrame(expenses_data, columns=['Category', 'Amount'])
        if not df.empty:
            # Ensure Amount is numeric
            df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
            df = df.dropna(subset=['Amount'])
            if not df.empty:
                fig = px.pie(
                    df, names='Category', values='Amount',
                    title='Expenses by Category (This Month)',
                )
                fig.update_layout(margin=dict(t=40, b=0, l=0, r=0))
                expense_chart = pio.to_html(fig, full_html=False,
                                            include_plotlyjs='cdn')

    return render_template('index.html', title='Dashboard',
                           transactions=transactions,
                           income=income_this_month,
                           expenses=expenses_this_month,
                           balance=net_balance_this_month,
                           expense_chart=expense_chart)


@bp.route('/add_transaction', methods=['GET', 'POST'])
@login_required
def add_transaction():
    form = TransactionForm()
    if form.validate_on_submit():
        transaction = Transaction(
            user_id=current_user.id,
            type=form.type.data,
            category=form.category.data.strip().title(),  # Basic normalization
            amount=form.amount.data,
            date=form.date.data,
            notes=form.notes.data,
        )
        db.session.add(transaction)
        db.session.commit()
        flash('Transaction added successfully!', 'success')
        return redirect(url_for('main.index'))
    return render_template('transaction_form.html', title='Add Transaction',
                           form=form, legend='New Transaction')


@bp.route('/edit_transaction/<int:transaction_id>', methods=['GET', 'POST'])
@login_required
def edit_transaction(transaction_id):
    transaction = db.session.get(Transaction, transaction_id)
    if transaction is None or transaction.owner != current_user:
        flash('Transaction not found or you do not have permission to edit it.',
              'danger')
        return redirect(url_for('main.index'))

    form = TransactionForm(obj=transaction)  # Pre-populate form
    if form.validate_on_submit():
        transaction.type = form.type.data
        transaction.category = form.category.data.strip().title()
        transaction.amount = form.amount.data
        transaction.date = form.date.data
        transaction.notes = form.notes.data
        db.session.commit()
        flash('Transaction updated successfully!', 'success')
        return redirect(url_for('main.index'))

    return render_template('transaction_form.html', title='Edit Transaction',
                           form=form, legend='Edit Transaction')


@bp.route('/delete_transaction/<int:transaction_id>', methods=['POST'])
@login_required
def delete_transaction(transaction_id):
    transaction = db.session.get(Transaction, transaction_id)
    if transaction is None or transaction.owner != current_user:
        flash('Transaction not found or you do not have permission to delete it.',
              'danger')
        return redirect(url_for('main.index'))

    db.session.delete(transaction)
    db.session.commit()
    flash('Transaction deleted successfully!', 'success')
    return redirect(url_for('main.index'))


@bp.route('/reports', methods=['GET', 'POST'])
@login_required
def reports():
    form = FilterForm(request.form)
    query = Transaction.query.filter_by(user_id=current_user.id)

    # Apply filters from GET args or the submitted form
    start_date = request.args.get('start_date') or form.start_date.data
    end_date = request.args.get('end_date') or form.end_date.data
    transaction_type = request.args.get('transaction_type') \
        or form.transaction_type.data
    category = request.args.get('category') or form.category.data

    if start_date:
        try:
            query = query.filter(Transaction.date >= start_date)
        except ValueError:
            flash('Invalid start date format. Please use YYYY-MM-DD.', 'warning')
    if end_date:
        try:
            query = query.filter(Transaction.date <= end_date)
        except ValueError:
            flash('Invalid end date format. Please use YYYY-MM-DD.', 'warning')
    if transaction_type:
        query = query.filter(Transaction.type == transaction_type)
    if category:
        # Case-insensitive search
        query = query.filter(Transaction.category.ilike(f'%{category}%'))

    transactions = query.order_by(Transaction.date.desc()).all()

    # Generate charts using Plotly
    income_vs_expense_chart = None
    spending_by_category_chart = None

    if transactions:
        df = pd.DataFrame([{
            'Date': t.date,
            'Type': t.type,
            'Category': t.category,
            'Amount': t.amount,
        } for t in transactions])

        if not df.empty:
            df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
            df = df.dropna(subset=['Amount'])

            if not df.empty:
                # 1. Income vs expense bar chart grouped by month
                df['Month'] = pd.to_datetime(df['Date']).dt.to_period('M').astype(str)
                monthly = df.groupby(['Month', 'Type'])['Amount'] \
                    .sum().unstack(fill_value=0).reset_index()

                y_cols = [c for c in ('income', 'expense') if c in monthly.columns]
                if not monthly.empty and y_cols:
                    fig1 = px.bar(monthly, x='Month', y=y_cols,
                                  barmode='group',
                                  title='Income vs Expenses Over Time')
                    fig1.update_layout(yaxis_title='Amount')
                    income_vs_expense_chart = pio.to_html(
                        fig1, full_html=False, include_plotlyjs='cdn')

                # 2. Spending by category pie chart (expenses only)
                expense_df = df[df['Type'] == 'expense']
                if not expense_df.empty:
                    summary = expense_df.groupby('Category')['Amount'] \
                        .sum().reset_index()
                    if not summary.empty:
                        fig2 = px.pie(summary, names='Category', values='Amount',
                                      title='Spending by Category')
                        spending_by_category_chart = pio.to_html(
                            fig2, full_html=False, include_plotlyjs='cdn')

    return render_template('reports.html', title='Reports',
                           form=form,
                           transactions=transactions,
                           income_vs_expense_chart=income_vs_expense_chart,
                           spending_by_category_chart=spending_by_category_chart,
                           start_date=start_date, end_date=end_date,
                           transaction_type=transaction_type, category=category)


@bp.route('/export/csv')
@login_required
def export_csv():
    # Reuse filter logic from reports
    query = Transaction.query.filter_by(user_id=current_user.id)

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    transaction_type = request.args.get('transaction_type')
    category = request.args.get('category')

    if start_date:
        try:
            query = query.filter(Transaction.date >= start_date)
        except ValueError:
            pass  # Ignore invalid date format for the export link
    if end_date:
        try:
            query = query.filter(Transaction.date <= end_date)
        except ValueError:
            pass
    if transaction_type:
        query = query.filter(Transaction.type == transaction_type)
    if category:
        query = query.filter(Transaction.category.ilike(f'%{category}%'))

    transactions = query.order_by(Transaction.date.desc()).all()

    # Generate CSV
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Date', 'Type', 'Category', 'Amount', 'Notes'])

    for t in transactions:
        writer.writerow([t.id, t.date.strftime('%Y-%m-%d'), t.type,
                         t.category, t.amount, t.notes])

    response = Response(output.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=transactions.csv'
    return response
