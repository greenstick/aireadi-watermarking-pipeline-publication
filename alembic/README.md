Generic single-database configuration.

## Creating a new migration

To create a new migration, use the alembic tool to generate the migration template.

```
alembic revision --autogenerate -m "DAC research purpose updates"
```

Depending on your `DB_CONNECTION_STRING` value in your `.env` you may need to
remove the `?options` portion from the database connection string.

Once you've successfully run the migration template generation, then you can
edit the file to add the new items to the schema. There are always two sections
to the migration file; an `upgrade()` and `downgrade` method. These respectively
add and remove the changes. The most common change to make will be adding new
columns to a table. Here's a simple example of what the migration would look
like for adding a single column:

```python
...
def upgrade() -> None:
    op.add_column('download_agreement',
                sa.Column('ai_use',
                        sa.String(),
                        nullable=True),
                schema='download')

def downgrade() -> None:
    op.drop_column('download_agreement', 'ai_use', schema='download')

```

This would add the `ai_use` column to the `download_agreement` table in the
`download` schema and provide cooresponding command to rollback the migration.

See the [alembic_utils](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-second-migration) documenation for further information,.

## Applying the migration

To apply the migration use the following command:

```
alembic upgrade head
```

This will apply all migrations that have not been applied.

In the event of a problem you can

See the [alembic documentation](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-second-migration) for further details and more complex examples.
