from orchestration.prefect_flow import retail_pipeline


def main():

    print("=" * 50)
    print("AI-POWERED RETAIL ANALYTICS SYSTEM")
    print("=" * 50)

    print("\nStarting Retail Data Pipeline...\n")

    try:

        retail_pipeline()

        print("\nPipeline execution completed.")

    except Exception as e:

        print("\nPipeline execution failed.")
        print("Error:", e)


if __name__ == "__main__":

    main()