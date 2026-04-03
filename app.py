from flask import Flask, render_template, request, jsonify
import pandas as pd
import plotly.graph_objects as go
import plotly
import json

app = Flask(__name__)


def load_and_clean_data():
    # part a - load, inspect + clean
    df = pd.read_csv('/Users/rahnuma/PycharmProjects/RH-CP321-A4/COVID_Country_Sample.csv', parse_dates=['date'])
    print(df.info())
    print(df.head())

    # missing values - fill 0 for NaN new_vaccinations
    df['new_vaccinations'] = df['new_vaccinations'].fillna(0)

    # mild outliers - IQR method for new_cases
    def winsorise_per_country(group):
        Q1 = group['new_cases'].quantile(0.25)
        Q3 = group['new_cases'].quantile(0.75)
        IQR = Q3 - Q1
        upper_bound = Q3 + 2.5 * IQR
        group['new_cases'] = group['new_cases'].clip(upper=upper_bound)
        return group

    df = df.groupby('country', group_keys=False).apply(winsorise_per_country)

    df.to_csv('Cleaned_COVID_Country_Sample.csv', index=False)

    return df


df_global = load_and_clean_data()


@app.route('/')
def index():
    countries = sorted(df_global['country'].unique().tolist())
    date_range = f"{df_global['date'].min().strftime('%Y-%m-%d')} to {df_global['date'].max().strftime('%Y-%m-%d')}"

    # part c - plotly figure
    initial_country = countries[0]
    fig = create_plot(initial_country, 'new_cases')

    # Convert to JSON for embedding
    graph_json = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template('index.html',
                           countries=countries,
                           date_range=date_range,
                           graph_json=graph_json)


@app.route('/data')
def get_data():
    # part d - event interaction
    country = request.args.get('country', 'Canada')
    metric = request.args.get('metric', 'new_cases')

    # filter by selected country
    df_country = df_global[df_global['country'] == country].copy()
    df_country = df_country.sort_values('date')

    # response
    response_data = {
        'dates': df_country['date'].dt.strftime('%Y-%m-%d').tolist(),
        'values': df_country[metric].tolist(),
        'country': country,
        'metric': metric
    }

    return jsonify(response_data)


def create_plot(country, metric):
    df_country = df_global[df_global['country'] == country].copy()
    df_country = df_country.sort_values('date')

    metric_labels = {
        'new_cases': 'New Cases',
        'new_vaccinations': 'New Vaccinations'
    }

    y_label = metric_labels.get(metric, metric.replace('_', ' ').title())

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df_country['date'],
        y=df_country[metric],
        mode='lines+markers',
        name=y_label,
        line=dict(color='#667eea', width=2),
        marker=dict(size=6)
    ))

    fig.update_layout(
        title=f'{y_label} Over Time - {country}',
        xaxis_title='Date',
        yaxis_title=y_label,
        yaxis=dict(rangemode='tozero'),
        hovermode='x unified',
        template='plotly_white',
        font=dict(size=12),
        showlegend=True,
        height=500
    )

    return fig


if __name__ == '__main__':
    app.run(debug=False)
